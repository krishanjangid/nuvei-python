"""Synchronous and asynchronous Nuvei API clients."""

from __future__ import annotations

import asyncio
import logging
import random
import time
import uuid
import warnings
from collections.abc import Sequence
from datetime import datetime, timezone
from typing import Any

import httpx

from ._endpoint import Endpoint
from .checksum import HashAlgorithm, build_checksum_string, calculate_checksum, json_ready
from .config import Environment, ServerConfig
from .exceptions import (
    APIError,
    AuthenticationError,
    ConfigurationError,
    ConnectError,
    DeclinedError,
    InvalidRequestError,
    InvalidResponseError,
    NuveiError,
    ServerError,
    SessionExpiredError,
    TransportError,
    UnknownOutcomeError,
    ValidationError,
)
from .services.advanced_apm import AdvancedAPMService
from .services.authentication import AuthenticationService
from .services.card_operations import CardOperationsService
from .services.disputes import DisputeService
from .services.financial import FinancialService
from .services.google_pay import GooglePayService
from .services.orders import OrderService
from .services.payments import PaymentService
from .services.subscriptions import SubscriptionService
from .services.three_d_secure import ThreeDSecureService
from .services.user_payment_options import UserPaymentOptionService
from .services.users import UserService

_SOURCE_APPLICATION = "PYTHON_SDK"
_BODY_EXCERPT_LENGTH = 500
_DEFAULT_TIMEOUT = 30.0

# https://docs.nuvei.com/documentation/integration/response-handling
_ERRORS_BY_CODE: dict[int, type[APIError]] = {
    1001: AuthenticationError,
    1013: AuthenticationError,
    1022: AuthenticationError,
    1069: SessionExpiredError,
    1019: InvalidRequestError,
    1040: InvalidRequestError,
    1041: InvalidRequestError,
    1060: InvalidRequestError,
    1066: InvalidRequestError,
}

_NOT_SENT = (httpx.ConnectError, httpx.ConnectTimeout, httpx.PoolTimeout, httpx.ProxyError, httpx.UnsupportedProtocol)

logger = logging.getLogger("nuvei")


def _timestamp() -> str:
    """Return current UTC time in ``YYYYMMDDHHmmss`` format."""
    return datetime.now(tz=timezone.utc).strftime("%Y%m%d%H%M%S")


def _uuid() -> str:
    return str(uuid.uuid4())


def _json_object(response: httpx.Response) -> dict[str, Any] | None:
    """Return the response body if it is a JSON object, otherwise *None*."""
    try:
        body = response.json()
    except (ValueError, RecursionError):
        return None
    return body if isinstance(body, dict) else None


def _invalid_response(response: httpx.Response, endpoint: str) -> InvalidResponseError:
    return InvalidResponseError(
        f"HTTP {response.status_code} from {endpoint} did not contain a JSON object",
        http_status=response.status_code,
        body_excerpt=response.text[:_BODY_EXCERPT_LENGTH],
    )


def _warn_deprecated(problem: str) -> None:
    # Level 4 is the line that creates the client: this function, _ClientBase and the client class come first.
    warnings.warn(f"{problem} and will be removed in 2.0.0", DeprecationWarning, stacklevel=4)


def _is_temporary(error: TransportError) -> bool:
    """Return whether a lookup that failed with *error* is worth sending again."""
    status = getattr(error, "http_status", None)
    return status is None or status >= 500


def _retry_delay(attempt: int) -> float:
    return random.uniform(0.5, 1.0) * 2.0 ** min(attempt, 3)


def _err_code(body: dict[str, Any]) -> int:
    try:
        return int(body["errCode"])
    except (KeyError, TypeError, ValueError, OverflowError):
        return -1


def _transaction_status(body: dict[str, Any]) -> str:
    """Return the transaction status in upper case, or ``""``.

    /p2pPayment calls it ``operationStatus``; /getTransactionDetails nests it and writes "Approved".
    """
    details = body.get("transactionDetails")
    nested = details.get("transactionStatus") if isinstance(details, dict) else None
    status = body.get("transactionStatus") or body.get("operationStatus") or nested
    return status.upper() if isinstance(status, str) else ""


def is_approved(response: dict[str, Any]) -> bool:
    """Return whether *response* reports an approved transaction.

    ``False`` does not mean declined: the status can also be ``REDIRECT`` or ``PENDING``.
    """
    return _transaction_status(response) == "APPROVED"


class _ClientBase:
    """Shared configuration for both sync and async clients."""

    def __init__(
        self,
        merchant_id: str,
        merchant_site_id: str,
        merchant_secret_key: str,
        environment: str | Environment = Environment.PRODUCTION,
        *,
        algorithm: HashAlgorithm = "sha256",
        request_validation: bool | None = None,
        timeout: float | httpx.Timeout | None = None,
        auto_inject_ip: bool | None = None,
        source_application: str | None = None,
        web_master_id: str | None = None,
        raise_on_decline: bool = False,
        base_url: str | None = None,
        max_retries: int = 0,
    ) -> None:
        if isinstance(max_retries, bool) or not isinstance(max_retries, int) or max_retries < 0:
            raise ConfigurationError("max_retries must be 0 or a positive whole number")
        if request_validation is not None:
            _warn_deprecated("request_validation has never done anything")
        if auto_inject_ip is not None:
            _warn_deprecated("auto_inject_ip has never done anything")
        self.merchant_id = str(merchant_id)
        self.merchant_site_id = str(merchant_site_id)
        self.merchant_secret_key = merchant_secret_key
        self.server_config = ServerConfig(environment, base_url=base_url)
        if self.server_config.environment in (Environment.INTEGRATION, Environment.QA):
            _warn_deprecated(f"The {self.server_config.environment.value!r} environment is not a Nuvei environment")
        self.algorithm: HashAlgorithm = algorithm
        self.request_validation = request_validation is not False
        self.timeout = _DEFAULT_TIMEOUT if timeout is None else timeout
        self._timeout_was_given = timeout is not None
        self.max_retries = max_retries
        self.auto_inject_ip = bool(auto_inject_ip)
        self.source_application = source_application or _SOURCE_APPLICATION
        self.web_master_id = web_master_id or ""
        self.raise_on_decline = raise_on_decline
        self._session_token: str | None = None

    @property
    def session_token(self) -> str | None:
        """Return the token from the last ``client.get_session_token()``. Deprecated: no request uses it."""
        warnings.warn(
            "session_token is not used by any request and will be removed in 2.0.0; keep the token yourself",
            DeprecationWarning,
            stacklevel=2,
        )
        return self._session_token

    # -- helpers exposed to service modules --

    def _inject_credentials(self, data: dict[str, Any]) -> dict[str, Any]:
        """Inject merchantId, merchantSiteId, clientRequestId, timeStamp,
        sourceApplication, and webMasterId."""
        data.setdefault("merchantId", self.merchant_id)
        data.setdefault("merchantSiteId", self.merchant_site_id)
        data.setdefault("clientRequestId", _uuid())
        data.setdefault("timeStamp", _timestamp())
        if self.source_application:
            data.setdefault("sourceApplication", self.source_application)
        if self.web_master_id:
            data.setdefault("webMasterId", self.web_master_id)
        return data

    def _sign(
        self,
        data: dict[str, Any],
        checksum_fields: Sequence[str],
    ) -> dict[str, Any]:
        """Inject credentials and compute + attach checksum."""
        data = self._inject_credentials(data)
        raw = build_checksum_string(
            data,
            checksum_fields,
            merchant_secret_key=self.merchant_secret_key,
            self_data={
                "merchantId": self.merchant_id,
                "merchantSiteId": self.merchant_site_id,
            },
        )
        data["checksum"] = calculate_checksum([raw], algorithm=self.algorithm)
        return data

    def _prepare(self, endpoint: Endpoint, params: dict[str, Any]) -> dict[str, Any]:
        """Return the request body for *endpoint*: params, credentials and checksum."""
        try:
            data: dict[str, Any] = json_ready(params)
            if endpoint.checksum is not None:
                return self._sign(data, endpoint.checksum)
        except RecursionError as exc:
            raise ValidationError("Request data is nested too deeply or refers to itself") from exc
        return self._inject_credentials(data) if endpoint.credentials else data

    def _cache_session_token(self, body: dict[str, Any]) -> None:
        """Cache the session token from a successful response."""
        token = body.get("sessionToken")
        if token:
            self._session_token = token

    def _build_request(self, http: httpx.Client | httpx.AsyncClient, url: str, data: dict[str, Any]) -> httpx.Request:
        if http.is_closed:
            raise NuveiError("The client is closed")
        try:
            if self._timeout_was_given:
                return http.build_request("POST", url, json=data, timeout=self.timeout)
            return http.build_request("POST", url, json=data)
        except (TypeError, ValueError) as exc:
            raise ValidationError(f"Request data cannot be sent as JSON ({type(exc).__name__})") from exc

    @classmethod
    def _http_status_error(cls, response: httpx.Response, endpoint: str) -> NuveiError:
        status = response.status_code
        logger.error("HTTP %s from %s", status, endpoint)
        body = _json_object(response)
        if body is None and response.content:
            return _invalid_response(response, endpoint)
        if body is not None and body.get("status") == "ERROR":
            return cls._api_error(body, endpoint, http_status=status)
        error = ServerError if status >= 500 else APIError
        return error(f"HTTP {status} from {endpoint}", response_body=body, http_status=status)

    @staticmethod
    def _transport_error(exc: httpx.HTTPError, endpoint: str) -> TransportError:
        logger.error("Transport error calling %s: %s", endpoint, exc)
        if isinstance(exc, _NOT_SENT):
            return ConnectError(f"Could not connect to call {endpoint}: {exc}")
        return UnknownOutcomeError(f"No usable response from {endpoint}: {exc}")

    def _read_body(self, response: httpx.Response, endpoint: str) -> dict[str, Any]:
        body = _json_object(response)
        if body is None:
            logger.error("Response from %s is not a JSON object", endpoint)
            raise _invalid_response(response, endpoint)
        logger.debug("Response from %s: status=%s errCode=%s", endpoint, body.get("status"), body.get("errCode"))
        return self._handle_response(body, endpoint, http_status=response.status_code)

    @classmethod
    def _handle_response(
        cls, body: dict[str, Any], endpoint_name: str, *, http_status: int | None = None
    ) -> dict[str, Any]:
        if body.get("status") == "ERROR":
            raise cls._api_error(body, endpoint_name, http_status=http_status)
        return body

    @staticmethod
    def _api_error(body: dict[str, Any], endpoint: str, *, http_status: int | None) -> APIError:
        err_code = _err_code(body)
        reason = body.get("reason") or "Unknown error"
        by_code = _ERRORS_BY_CODE.get(err_code, APIError)
        error = AuthenticationError if endpoint == "getSessionToken" else by_code
        return error(
            f"{endpoint} failed: {reason}",
            err_code=err_code,
            status="ERROR",
            reason=reason,
            response_body=body,
            http_status=http_status,
        )

    def _delay_before_retry(self, endpoint: Endpoint, error: TransportError, attempt: int) -> float | None:
        """Return how long to wait before attempt *attempt* + 1, or *None* to give up.

        Only lookups are repeated. A call that moves money or creates something never is.
        """
        if not endpoint.read_only or attempt >= self.max_retries or not _is_temporary(error):
            return None
        delay = _retry_delay(attempt)
        logger.warning("Retrying %s in %.1fs (%s)", endpoint.name, delay, type(error).__name__)
        return delay

    def _check_decline(self, endpoint: Endpoint, body: dict[str, Any]) -> dict[str, Any]:
        """Raise ``DeclinedError`` if asked to. A lookup that finds a decline did not itself fail."""
        status = _transaction_status(body)
        if self.raise_on_decline and not endpoint.read_only and status in ("DECLINED", "ERROR"):
            reason = body.get("gwErrorReason") or "no reason given"
            message = f"{endpoint.name}: transaction {status}: {reason}"
            raise DeclinedError(message, transaction_status=status, response_body=body)
        return body


class Nuvei(_ClientBase):
    """Synchronous Nuvei API client.

    Usage::

        from nuvei import Nuvei

        client = Nuvei(
            merchant_id="...",
            merchant_site_id="...",
            merchant_secret_key="...",
            environment="test",
        )
        session = client.get_session_token()
    """

    def __init__(self, *args: Any, http_client: httpx.Client | None = None, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        self._owns_http = http_client is None
        self._http = httpx.Client(timeout=self.timeout) if http_client is None else http_client

        self.authentication = AuthenticationService(self)
        self.payments = PaymentService(self)
        self.financial = FinancialService(self)
        self.three_d_secure = ThreeDSecureService(self)
        self.card_operations = CardOperationsService(self)
        self.users = UserService(self)
        self.user_payment_options = UserPaymentOptionService(self)
        self.subscriptions = SubscriptionService(self)
        self.orders = OrderService(self)
        self.advanced_apm = AdvancedAPMService(self)
        self.google_pay = GooglePayService(self)
        self.disputes = DisputeService(self)

    # -- convenience shortcuts --

    def get_session_token(self, **kwargs: Any) -> dict[str, Any]:
        result = self.authentication.get_session_token(**kwargs)
        self._cache_session_token(result)
        return result

    def open_order(self, **kwargs: Any) -> dict[str, Any]:
        return self.orders.open_order(**kwargs)

    # -- low-level request --

    def _send(self, endpoint: Endpoint, params: dict[str, Any]) -> dict[str, Any]:
        attempt = 0
        while True:
            # Built again each time: Nuvei can refuse a clientRequestId it has already seen.
            data = self._prepare(endpoint, params)
            try:
                return self._check_decline(endpoint, self.request(endpoint.name, data))
            except TransportError as exc:
                delay = self._delay_before_retry(endpoint, exc, attempt)
                if delay is None:
                    raise
            time.sleep(delay)
            attempt += 1

    def request(self, endpoint: str, data: dict[str, Any]) -> dict[str, Any]:
        """POST *data* as JSON to the given *endpoint* and return the parsed response."""
        url = self.server_config.endpoint(endpoint)
        logger.debug("POST %s", url)
        request = self._build_request(self._http, url, data)
        try:
            resp = self._http.send(request, follow_redirects=False)
            resp.raise_for_status()
        except httpx.HTTPStatusError as exc:
            raise self._http_status_error(exc.response, endpoint) from exc
        except httpx.HTTPError as exc:
            raise self._transport_error(exc, endpoint) from exc
        return self._read_body(resp, endpoint)

    def close(self) -> None:
        """Close the connection pool, unless it came from ``http_client``."""
        if self._owns_http:
            self._http.close()

    def __enter__(self) -> Nuvei:
        return self

    def __exit__(self, *args: Any) -> None:
        self.close()


class AsyncNuvei(_ClientBase):
    """Asynchronous Nuvei API client (backed by ``httpx.AsyncClient``).

    Usage::

        import asyncio
        from nuvei import AsyncNuvei

        async def main():
            async with AsyncNuvei(
                merchant_id="...",
                merchant_site_id="...",
                merchant_secret_key="...",
                environment="test",
            ) as client:
                session = await client.get_session_token()

        asyncio.run(main())
    """

    def __init__(self, *args: Any, http_client: httpx.AsyncClient | None = None, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        self._owns_http = http_client is None
        self._http = httpx.AsyncClient(timeout=self.timeout) if http_client is None else http_client

        self.authentication = AuthenticationService(self)
        self.payments = PaymentService(self)
        self.financial = FinancialService(self)
        self.three_d_secure = ThreeDSecureService(self)
        self.card_operations = CardOperationsService(self)
        self.users = UserService(self)
        self.user_payment_options = UserPaymentOptionService(self)
        self.subscriptions = SubscriptionService(self)
        self.orders = OrderService(self)
        self.advanced_apm = AdvancedAPMService(self)
        self.google_pay = GooglePayService(self)
        self.disputes = DisputeService(self)

    async def get_session_token(self, **kwargs: Any) -> dict[str, Any]:
        result = await self.authentication.get_session_token(**kwargs)
        self._cache_session_token(result)
        return result

    async def open_order(self, **kwargs: Any) -> dict[str, Any]:
        return await self.orders.open_order(**kwargs)

    async def _send(self, endpoint: Endpoint, params: dict[str, Any]) -> dict[str, Any]:
        attempt = 0
        while True:
            # Built again each time: Nuvei can refuse a clientRequestId it has already seen.
            data = self._prepare(endpoint, params)
            try:
                return self._check_decline(endpoint, await self.request(endpoint.name, data))
            except TransportError as exc:
                delay = self._delay_before_retry(endpoint, exc, attempt)
                if delay is None:
                    raise
            await asyncio.sleep(delay)
            attempt += 1

    async def request(self, endpoint: str, data: dict[str, Any]) -> dict[str, Any]:
        url = self.server_config.endpoint(endpoint)
        logger.debug("POST %s", url)
        request = self._build_request(self._http, url, data)
        try:
            resp = await self._http.send(request, follow_redirects=False)
            resp.raise_for_status()
        except httpx.HTTPStatusError as exc:
            raise self._http_status_error(exc.response, endpoint) from exc
        except httpx.HTTPError as exc:
            raise self._transport_error(exc, endpoint) from exc
        return self._read_body(resp, endpoint)

    async def close(self) -> None:
        """Close the connection pool, unless it came from ``http_client``."""
        if self._owns_http:
            await self._http.aclose()

    async def __aenter__(self) -> AsyncNuvei:
        return self

    async def __aexit__(self, *args: Any) -> None:
        await self.close()
