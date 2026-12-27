"""Synchronous and asynchronous Nuvei API clients."""

from __future__ import annotations

import logging
import uuid
from collections.abc import Sequence
from datetime import datetime, timezone
from typing import Any

import httpx

from ._endpoint import Endpoint
from .checksum import HashAlgorithm, build_checksum_string, calculate_checksum, json_ready
from .config import Environment, ServerConfig
from .exceptions import APIError, AuthenticationError, InvalidResponseError, TransportError, ValidationError
from .services.advanced_apm import AdvancedAPMService
from .services.authentication import AuthenticationService
from .services.card_operations import CardOperationsService
from .services.financial import FinancialService
from .services.orders import OrderService
from .services.payments import PaymentService
from .services.subscriptions import SubscriptionService
from .services.three_d_secure import ThreeDSecureService
from .services.user_payment_options import UserPaymentOptionService
from .services.users import UserService

_SOURCE_APPLICATION = "PYTHON_SDK"
_BODY_EXCERPT_LENGTH = 500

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
        request_validation: bool = True,
        timeout: float = 30.0,
        auto_inject_ip: bool = False,
        source_application: str | None = None,
        web_master_id: str | None = None,
    ) -> None:
        self.merchant_id = str(merchant_id)
        self.merchant_site_id = str(merchant_site_id)
        self.merchant_secret_key = merchant_secret_key
        self.server_config = ServerConfig(environment)
        self.algorithm: HashAlgorithm = algorithm
        self.request_validation = request_validation
        self.timeout = timeout
        self.auto_inject_ip = auto_inject_ip
        self.source_application = source_application or _SOURCE_APPLICATION
        self.web_master_id = web_master_id or ""
        self._session_token: str | None = None

    @property
    def session_token(self) -> str | None:
        """Return the cached session token, if any."""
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

    @staticmethod
    def _build_request(http: httpx.Client | httpx.AsyncClient, url: str, data: dict[str, Any]) -> httpx.Request:
        try:
            return http.build_request("POST", url, json=data)
        except (TypeError, ValueError) as exc:
            raise ValidationError(f"Request data cannot be sent as JSON ({type(exc).__name__})") from exc

    @staticmethod
    def _http_status_error(response: httpx.Response, endpoint: str) -> APIError | InvalidResponseError:
        logger.error("HTTP %s from %s", response.status_code, endpoint)
        body = _json_object(response)
        if body is None and response.content:
            return _invalid_response(response, endpoint)
        return APIError(
            f"HTTP {response.status_code} from {endpoint}",
            err_code=response.status_code,
            response_body=body,
        )

    @staticmethod
    def _transport_error(exc: httpx.HTTPError, endpoint: str) -> TransportError:
        logger.error("Transport error calling %s: %s", endpoint, exc)
        return TransportError(f"Transport error calling {endpoint}: {exc}")

    def _read_body(self, response: httpx.Response, endpoint: str) -> dict[str, Any]:
        body = _json_object(response)
        if body is None:
            logger.error("Response from %s is not a JSON object", endpoint)
            raise _invalid_response(response, endpoint)
        logger.debug("Response from %s: status=%s errCode=%s", endpoint, body.get("status"), body.get("errCode"))
        return self._handle_response(body, endpoint)

    @staticmethod
    def _handle_response(body: dict[str, Any], endpoint_name: str) -> dict[str, Any]:
        err_code = body.get("errCode", -1)
        status = body.get("status", "")

        if err_code != 0 and status == "ERROR":
            reason = body.get("reason", "Unknown error")
            exc_cls = AuthenticationError if endpoint_name == "getSessionToken" else APIError
            raise exc_cls(
                f"{endpoint_name} failed: {reason}",
                err_code=err_code,
                status=status,
                reason=reason,
                response_body=body,
            )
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

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        self._http = httpx.Client(timeout=self.timeout)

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

    # -- convenience shortcuts --

    def get_session_token(self, **kwargs: Any) -> dict[str, Any]:
        result = self.authentication.get_session_token(**kwargs)
        self._cache_session_token(result)
        return result

    def open_order(self, **kwargs: Any) -> dict[str, Any]:
        return self.orders.open_order(**kwargs)

    # -- low-level request --

    def _send(self, endpoint: Endpoint, params: dict[str, Any]) -> dict[str, Any]:
        return self.request(endpoint.name, self._prepare(endpoint, params))

    def request(self, endpoint: str, data: dict[str, Any]) -> dict[str, Any]:
        """POST *data* as JSON to the given *endpoint* and return the parsed response."""
        url = self.server_config.endpoint(endpoint)
        logger.debug("POST %s", url)
        request = self._build_request(self._http, url, data)
        try:
            resp = self._http.send(request)
            resp.raise_for_status()
        except httpx.HTTPStatusError as exc:
            raise self._http_status_error(exc.response, endpoint) from exc
        except httpx.HTTPError as exc:
            raise self._transport_error(exc, endpoint) from exc
        return self._read_body(resp, endpoint)

    def close(self) -> None:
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

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        self._http = httpx.AsyncClient(timeout=self.timeout)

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

    async def get_session_token(self, **kwargs: Any) -> dict[str, Any]:
        result = await self.authentication.get_session_token(**kwargs)
        self._cache_session_token(result)
        return result

    async def open_order(self, **kwargs: Any) -> dict[str, Any]:
        return await self.orders.open_order(**kwargs)

    async def _send(self, endpoint: Endpoint, params: dict[str, Any]) -> dict[str, Any]:
        return await self.request(endpoint.name, self._prepare(endpoint, params))

    async def request(self, endpoint: str, data: dict[str, Any]) -> dict[str, Any]:
        url = self.server_config.endpoint(endpoint)
        logger.debug("POST %s", url)
        request = self._build_request(self._http, url, data)
        try:
            resp = await self._http.send(request)
            resp.raise_for_status()
        except httpx.HTTPStatusError as exc:
            raise self._http_status_error(exc.response, endpoint) from exc
        except httpx.HTTPError as exc:
            raise self._transport_error(exc, endpoint) from exc
        return self._read_body(resp, endpoint)

    async def close(self) -> None:
        await self._http.aclose()

    async def __aenter__(self) -> AsyncNuvei:
        return self

    async def __aexit__(self, *args: Any) -> None:
        await self.close()
