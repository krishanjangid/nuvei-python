"""Synchronous and asynchronous Nuvei API clients."""

from __future__ import annotations

import asyncio
import time
import uuid
import warnings
from collections.abc import Sequence
from datetime import datetime, timezone
from typing import Any

import httpx

from ._endpoint import ALL_URLS, Endpoint
from ._hosted_page import PAYMENT_PAGE_URLS, WITHDRAWAL_PAGE_URLS, HostedPage, sign_page
from ._transport import (
    DEFAULT_TIMEOUT,
    check_max_retries,
    invalid_response,
    is_temporary,
    json_object,
    logger,
    retry_delay,
    transport_error,
)
from ._urls import UrlDefaults, check_url_details, with_default_urls
from .checksum import HashAlgorithm, build_checksum_string, calculate_checksum, json_ready
from .config import NOT_GIVEN, Environment, ServerConfig, environment_or_default
from .exceptions import (
    APIError,
    AuthenticationError,
    DeclinedError,
    InvalidRequestError,
    NuveiError,
    ServerError,
    SessionExpiredError,
    TransportError,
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
from .services.paze import PazeService
from .services.subscriptions import SubscriptionService
from .services.three_d_secure import ThreeDSecureService
from .services.user_payment_options import UserPaymentOptionService
from .services.users import UserService
from .services.withdrawals import WithdrawalService

_SOURCE_APPLICATION = "PYTHON_SDK"
_SECRET_KEY_WARNING = (
    "client.merchant_secret_key will be removed in 2.0.0. Keep the key yourself, and create a new client to change it"
)

# https://docs.nuvei.com/documentation/integration/response-handling
_ERRORS_BY_CODE: dict[int, type[APIError]] = {
    1001: AuthenticationError,
    1013: AuthenticationError,
    1022: AuthenticationError,
    9000: AuthenticationError,  # an invalid checksum, from the withdrawal API
    1069: SessionExpiredError,
    1019: InvalidRequestError,
    1040: InvalidRequestError,
    1041: InvalidRequestError,
    1060: InvalidRequestError,
    1066: InvalidRequestError,
}


def _timestamp() -> str:
    """Return current UTC time in ``YYYYMMDDHHmmss`` format."""
    return datetime.now(tz=timezone.utc).strftime("%Y%m%d%H%M%S")


def _uuid() -> str:
    return str(uuid.uuid4())


def _warn_deprecated(problem: str) -> None:
    # Level 4 is the line that creates the client: this function, _ClientBase and the client class come first.
    warnings.warn(f"{problem} and will be removed in 2.0.0", DeprecationWarning, stacklevel=4)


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
        merchant_id: str | int,
        merchant_site_id: str | int,
        merchant_secret_key: str,
        environment: str | Environment = NOT_GIVEN,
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
        url_details: UrlDefaults | None = None,
    ) -> None:
        if request_validation is not None:
            _warn_deprecated("request_validation has never done anything")
        if auto_inject_ip is not None:
            _warn_deprecated("auto_inject_ip has never done anything")
        self.merchant_id = str(merchant_id)
        self.merchant_site_id = str(merchant_site_id)
        self._merchant_secret_key = merchant_secret_key
        self.server_config = ServerConfig(environment_or_default(environment), base_url=base_url)
        if self.server_config.environment in (Environment.INTEGRATION, Environment.QA):
            _warn_deprecated(f"The {self.server_config.environment.value!r} environment is not a Nuvei environment")
        self.algorithm: HashAlgorithm = algorithm
        self.request_validation = request_validation is not False
        self.timeout = DEFAULT_TIMEOUT if timeout is None else timeout
        self._timeout_was_given = timeout is not None
        self.max_retries = check_max_retries(max_retries)
        self.auto_inject_ip = bool(auto_inject_ip)
        self.source_application = source_application or _SOURCE_APPLICATION
        self.web_master_id = web_master_id or ""
        self.raise_on_decline = raise_on_decline
        self._url_details = check_url_details(url_details, ALL_URLS)
        self._session_token: str | None = None

    def __repr__(self) -> str:
        return (
            f"{type(self).__name__}(merchant_id={self.merchant_id!r}, merchant_site_id={self.merchant_site_id!r}, "
            f"base_url={self.server_config.base_url!r})"
        )

    @property
    def merchant_secret_key(self) -> str:
        """Return the secret key. Deprecated: it will be private in 2.0.0."""
        warnings.warn(_SECRET_KEY_WARNING, DeprecationWarning, stacklevel=2)
        return self._merchant_secret_key

    @merchant_secret_key.setter
    def merchant_secret_key(self, value: str) -> None:
        warnings.warn(_SECRET_KEY_WARNING, DeprecationWarning, stacklevel=2)
        self._merchant_secret_key = value

    @property
    def session_token(self) -> str | None:
        """Return the token from the last ``client.get_session_token()``. Deprecated: no request uses it."""
        warnings.warn(
            "session_token is not used by any request and will be removed in 2.0.0; keep the token yourself",
            DeprecationWarning,
            stacklevel=2,
        )
        return self._session_token

    def payment_page(self, **fields: Any) -> HostedPage:
        """Return a signed link to Nuvei's Payment Page or Cashier. Makes no request.

        Nuvei names these fields differently from the rest of its API: ``total_amount``, not ``totalAmount``.

        Required kwargs:
            total_amount, currency, user_token_id, item_name_1, item_amount_1, item_quantity_1
        Optional kwargs:
            Any field in Nuvei's list, such as email, country, payment_method, success_url or notify_url:
            https://docs.nuvei.com/documentation/accept-payment/payment-page/input-parameters/
        """
        return self._hosted_page("purchase.do", PAYMENT_PAGE_URLS, fields, "time_stamp", "%Y-%m-%d.%H:%M:%S")

    def withdrawal_page(self, **fields: Any) -> HostedPage:
        """Return a signed link to the page where a customer asks for a withdrawal. Makes no request.

        The customer must already exist: see ``client.users.create_user``.

        Required kwargs:
            user_token_id, user_token (``"auto"``), wd_amount, wd_currency, wd_min_amount, wd_max_amount
        Optional kwargs:
            Any field in Nuvei's list, such as wd_open_amount, layout, successUrl or failUrl:
            https://docs.nuvei.com/documentation/accept-payment/payment-page/cashier/withdrawal-guide/
        """
        return self._hosted_page(
            "withdrawal/withdraw.do", WITHDRAWAL_PAGE_URLS, fields, "timeStamp", "%Y%m%d%H%M%S"
        )

    def _hosted_page(
        self, path: str, url_names: dict[str, str], fields: dict[str, Any], time_field: str, time_format: str
    ) -> HostedPage:
        params = {
            "merchant_id": self.merchant_id,
            "merchant_site_id": self.merchant_site_id,
            time_field: datetime.now(tz=timezone.utc).strftime(time_format),
            **{url_names[name]: url for name, url in self._url_details.items() if name in url_names},
            **fields,
        }
        action = f"{self.server_config.base_url}/ppp/{path}"
        return sign_page(action, params, secret_key=self._merchant_secret_key, algorithm=self.algorithm)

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
            merchant_secret_key=self._merchant_secret_key,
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
            defaults = {name: url for name, url in self._url_details.items() if name in endpoint.urls}
            data = with_default_urls(data, defaults)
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

    def _build_request(
        self, http: httpx.Client | httpx.AsyncClient, method: str, url: str, data: dict[str, Any]
    ) -> httpx.Request:
        if http.is_closed:
            raise NuveiError("The client is closed")
        options: dict[str, Any] = {"params": data} if method == "GET" else {"json": data}
        if self._timeout_was_given:
            options["timeout"] = self.timeout
        try:
            return http.build_request(method, url, **options)
        except (TypeError, ValueError, httpx.InvalidURL) as exc:
            raise ValidationError(f"Request data cannot be sent as JSON ({type(exc).__name__})") from exc

    @classmethod
    def _http_status_error(cls, response: httpx.Response, endpoint: str) -> NuveiError:
        status = response.status_code
        logger.error("HTTP %s from %s", status, endpoint)
        body = json_object(response)
        if body is None and response.content:
            return invalid_response(response, endpoint)
        if body is not None and body.get("status") == "ERROR":
            return cls._api_error(body, endpoint, http_status=status)
        error = ServerError if status >= 500 else APIError
        return error(f"HTTP {status} from {endpoint}", response_body=body, http_status=status)

    def _read_body(self, response: httpx.Response, endpoint: str) -> dict[str, Any]:
        body = json_object(response)
        if body is None:
            logger.error("Response from %s is not a JSON object", endpoint)
            raise invalid_response(response, endpoint)
        logger.debug("Response from %s: status=%s errCode=%s", endpoint, body.get("status"), body.get("errCode"))
        self._handle_response(body, endpoint, http_status=response.status_code)
        if not isinstance(body.get("status"), str) or not body["status"]:
            logger.error("Response from %s has no status", endpoint)
            raise invalid_response(response, endpoint, "did not say whether it succeeded")
        return body

    @classmethod
    def _handle_response(
        cls, body: dict[str, Any], endpoint_name: str, *, http_status: int | None = None
    ) -> dict[str, Any]:
        if str(body.get("status")).upper() == "ERROR":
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
        if not endpoint.read_only or attempt >= self.max_retries or not is_temporary(error):
            return None
        delay = retry_delay(attempt)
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

    def __init__(
        self,
        merchant_id: str | int,
        merchant_site_id: str | int,
        merchant_secret_key: str,
        environment: str | Environment = NOT_GIVEN,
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
        url_details: UrlDefaults | None = None,
        http_client: httpx.Client | None = None,
    ) -> None:
        super().__init__(
            merchant_id,
            merchant_site_id,
            merchant_secret_key,
            environment,
            algorithm=algorithm,
            request_validation=request_validation,
            timeout=timeout,
            auto_inject_ip=auto_inject_ip,
            source_application=source_application,
            web_master_id=web_master_id,
            raise_on_decline=raise_on_decline,
            base_url=base_url,
            max_retries=max_retries,
            url_details=url_details,
        )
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
        self.paze = PazeService(self)
        self.disputes = DisputeService(self)
        self.withdrawals = WithdrawalService(self)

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
                send = self._get if endpoint.method == "GET" else self.request
                return self._check_decline(endpoint, send(endpoint.name, data))
            except TransportError as exc:
                delay = self._delay_before_retry(endpoint, exc, attempt)
                if delay is None:
                    raise
            time.sleep(delay)
            attempt += 1

    def request(self, endpoint: str, data: dict[str, Any]) -> dict[str, Any]:
        """POST *data* as JSON to the given *endpoint* and return the parsed response."""
        return self._exchange("POST", endpoint, data)

    def _get(self, endpoint: str, data: dict[str, Any]) -> dict[str, Any]:
        return self._exchange("GET", endpoint, data)

    def _exchange(self, method: str, endpoint: str, data: dict[str, Any]) -> dict[str, Any]:
        url = self.server_config.endpoint(endpoint)
        logger.debug("%s %s", method, url)
        request = self._build_request(self._http, method, url, data)
        try:
            resp = self._http.send(request, follow_redirects=False)
            resp.raise_for_status()
        except httpx.HTTPStatusError as exc:
            raise self._http_status_error(exc.response, endpoint) from exc
        except httpx.HTTPError as exc:
            raise transport_error(exc, endpoint) from exc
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

    def __init__(
        self,
        merchant_id: str | int,
        merchant_site_id: str | int,
        merchant_secret_key: str,
        environment: str | Environment = NOT_GIVEN,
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
        url_details: UrlDefaults | None = None,
        http_client: httpx.AsyncClient | None = None,
    ) -> None:
        super().__init__(
            merchant_id,
            merchant_site_id,
            merchant_secret_key,
            environment,
            algorithm=algorithm,
            request_validation=request_validation,
            timeout=timeout,
            auto_inject_ip=auto_inject_ip,
            source_application=source_application,
            web_master_id=web_master_id,
            raise_on_decline=raise_on_decline,
            base_url=base_url,
            max_retries=max_retries,
            url_details=url_details,
        )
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
        self.paze = PazeService(self)
        self.disputes = DisputeService(self)
        self.withdrawals = WithdrawalService(self)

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
                send = self._get if endpoint.method == "GET" else self.request
                return self._check_decline(endpoint, await send(endpoint.name, data))
            except TransportError as exc:
                delay = self._delay_before_retry(endpoint, exc, attempt)
                if delay is None:
                    raise
            await asyncio.sleep(delay)
            attempt += 1

    async def request(self, endpoint: str, data: dict[str, Any]) -> dict[str, Any]:
        return await self._exchange("POST", endpoint, data)

    async def _get(self, endpoint: str, data: dict[str, Any]) -> dict[str, Any]:
        return await self._exchange("GET", endpoint, data)

    async def _exchange(self, method: str, endpoint: str, data: dict[str, Any]) -> dict[str, Any]:
        url = self.server_config.endpoint(endpoint)
        logger.debug("%s %s", method, url)
        request = self._build_request(self._http, method, url, data)
        try:
            resp = await self._http.send(request, follow_redirects=False)
            resp.raise_for_status()
        except httpx.HTTPStatusError as exc:
            raise self._http_status_error(exc.response, endpoint) from exc
        except httpx.HTTPError as exc:
            raise transport_error(exc, endpoint) from exc
        return self._read_body(resp, endpoint)

    async def close(self) -> None:
        """Close the connection pool, unless it came from ``http_client``."""
        if self._owns_http:
            await self._http.aclose()

    async def __aenter__(self) -> AsyncNuvei:
        return self

    async def __aexit__(self, *args: Any) -> None:
        await self.close()
