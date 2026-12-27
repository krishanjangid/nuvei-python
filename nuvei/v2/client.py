"""Synchronous and asynchronous clients for Nuvei's REST 2.0 API."""

from __future__ import annotations

import asyncio
import re
import time
import uuid
from decimal import Decimal
from typing import Any
from urllib.parse import quote

import httpx

from .._transport import (
    DEFAULT_TIMEOUT,
    check_max_retries,
    invalid_response,
    is_temporary,
    json_object,
    logger,
    retry_delay,
    transport_error,
)
from .._urls import UrlDefaults, check_url_details, with_default_urls
from ..config import NOT_GIVEN, Environment, check_base_url, environment_or_default
from ..exceptions import (
    APIError,
    AuthenticationError,
    ConfigurationError,
    ConnectError,
    DeclinedError,
    InvalidRequestError,
    NuveiError,
    ServerError,
    StillProcessingError,
    TransportError,
    ValidationError,
)
from ._endpoint import Endpoint
from ._json import dumps, with_extra
from .services.accounts import AccountsService, AsyncAccountsService
from .services.apple_pay import ApplePayService, AsyncApplePayService
from .services.balances import AsyncBalancesService, BalancesService
from .services.currency import AsyncCurrencyService, CurrencyService
from .services.data import AsyncDataService, DataService
from .services.disputes import AsyncDisputesService, DisputesService
from .services.google_pay import AsyncGooglePayService, GooglePayService
from .services.orders import AsyncOrdersService, OrdersService
from .services.payments import AsyncPaymentsService, PaymentsService
from .services.paypal import AsyncPayPalService, PayPalService
from .services.paze import AsyncPazeService, PazeService
from .types.payments import UrlDetails

_BASE_URLS = {
    Environment.PRODUCTION: "https://api.nuvei.com",
    Environment.TEST: "https://api-sandbox.nuvei.com",
}
_HEADER_VALUE = re.compile(r"[\x21-\x7e]+")
_STILL_PROCESSING = "5300.1003"
_STATUSES = {
    status.lower(): status
    for status in (
        "success",
        "error",
        "approved",
        "authorizedOnly",
        "declined",
        "pending",
        "redirect",
        "challenge",
        "fingerprint",
        "actionRequired",
        "authenticated",
        "authenticationNotSupported",
        "updated",
    )
}


def _base_url(environment: str | Environment, base_url: str | None) -> str:
    if base_url is not None:
        return check_base_url(base_url)
    try:
        return _BASE_URLS[Environment(environment)]
    except (KeyError, ValueError):
        raise ConfigurationError(f"Unknown environment {environment!r}; use 'prod' or 'test'") from None


def _credentials(api_key: str | None, access_token: str | None) -> dict[str, str]:
    if (api_key is None) == (access_token is None):
        raise ConfigurationError("Pass either api_key or access_token")
    name, secret = ("api_key", api_key) if access_token is None else ("access_token", access_token)
    if not isinstance(secret, str) or not _HEADER_VALUE.fullmatch(secret):
        raise ConfigurationError(f"{name} must be a non-empty string without spaces or line breaks")
    return {"x-api-key": secret} if access_token is None else {"authorization": f"Bearer {secret}"}


def _path(endpoint: Endpoint, values: dict[str, Any]) -> str:
    path = endpoint.path
    for name, value in values.items():
        # "." and ".." would point the call at a different resource.
        if not isinstance(value, str) or value in ("", ".", ".."):
            raise ValidationError(f"{name} must be a non-empty string")
        try:
            path = path.replace(f"{{{name}}}", quote(value, safe=""))
        except UnicodeError:
            raise ValidationError(f"{name} contains characters that cannot be sent") from None
    return path


def _status(body: dict[str, Any]) -> str:
    # Nuvei's file upload example has "SUCCESS" where its schema has "success".
    return get_status(body).lower()


def _error_details(body: dict[str, Any]) -> tuple[str | None, str]:
    result = body.get("result")
    errors = result.get("errors") if isinstance(result, dict) else None
    if not isinstance(errors, dict):
        return None, "no reason given"
    code = errors.get("code")
    return (code if isinstance(code, str) else None), str(errors.get("reason") or "no reason given")


def get_status(response: Any) -> str:
    """Return ``result.status`` from a response or a webhook, spelled as in Nuvei's documentation.

    A status the SDK does not know is returned as Nuvei sent it, and a missing one as ``""``.
    """
    result = response.get("result") if isinstance(response, dict) else None
    status = result.get("status") if isinstance(result, dict) else None
    return _STATUSES.get(status.lower(), status) if isinstance(status, str) else ""


def is_approved(response: Any) -> bool:
    """Return whether *response*, or a webhook, reports an approved transaction.

    That includes an approved ``Auth``, which Nuvei reports as ``authorizedOnly``; it still has to be settled.
    ``False`` does not mean declined: the status can also be ``pending``, ``redirect`` or ``challenge``.
    """
    return isinstance(response, dict) and _status(response) in ("approved", "authorizedonly")


class _ClientBase:
    def __init__(
        self,
        api_key: str | None,
        access_token: str | None,
        environment: str | Environment,
        base_url: str | None,
        timeout: float | httpx.Timeout | None,
        max_retries: int,
        raise_on_decline: bool,
        url_details: UrlDefaults | None,
    ) -> None:
        self._credentials = _credentials(api_key, access_token)
        self.base_url = _base_url(environment_or_default(environment), base_url)
        self.timeout = DEFAULT_TIMEOUT if timeout is None else timeout
        self._timeout_was_given = timeout is not None
        self.max_retries = check_max_retries(max_retries)
        self.raise_on_decline = raise_on_decline
        self._url_details = check_url_details(url_details, tuple(UrlDetails.__annotations__))

    def __repr__(self) -> str:
        return f"{type(self).__name__}(base_url={self.base_url!r})"

    def _build(
        self,
        http: httpx.Client | httpx.AsyncClient,
        endpoint: Endpoint,
        *,
        path: dict[str, Any] | None = None,
        query: dict[str, Any] | None = None,
        body: Any = None,
        extra_body: Any = None,
        idempotency_key: str | None = None,
    ) -> httpx.Request:
        if http.is_closed:
            raise NuveiError("The client is closed")
        headers = {"accept": "application/json", **self._credentials}
        options: dict[str, Any] = {"timeout": self.timeout} if self._timeout_was_given else {}
        if endpoint.idempotent:
            key = str(uuid.uuid4()) if idempotency_key is None else idempotency_key
            if not isinstance(key, str) or not _HEADER_VALUE.fullmatch(key):
                raise ValidationError("idempotency_key must be a non-empty string without spaces or line breaks")
            headers["idempotency-key"] = key
        if not endpoint.read_only:
            headers["content-type"] = "application/json"
            try:
                data = body if extra_body is None else with_extra(body, extra_body)
                if endpoint.url_details and isinstance(data, dict):
                    data = with_default_urls(data, self._url_details)
                options["content"] = dumps(data)
            except NuveiError:
                raise
            except RecursionError:
                raise ValidationError("Request data is nested too deeply or refers to itself") from None
            except ValueError:
                raise ValidationError("Request data contains a number that is too long") from None
        if query:
            options["params"] = {name: value for name, value in query.items() if value is not None}
        url = self.base_url + _path(endpoint, path or {})
        try:
            return http.build_request(endpoint.method, url, headers=headers, **options)
        except (httpx.InvalidURL, UnicodeError):
            raise ValidationError(f"The path or query values for {endpoint.name} cannot be sent") from None

    def _read(self, response: httpx.Response, endpoint: Endpoint) -> dict[str, Any]:
        body = json_object(response, parse_float=Decimal)
        http_status = response.status_code
        logger.debug("HTTP %s from %s", http_status, endpoint.name)
        if body is None:
            raise invalid_response(response, endpoint.name)
        status = _status(body)
        if response.is_success and (endpoint.reports_transaction or status not in ("declined", "error")):
            return body
        code, reason = _error_details(body)
        # Nuvei sends some declines with HTTP 422 or 500. They are still final answers.
        if status == "declined" and (endpoint.idempotent or endpoint.reports_transaction):
            if self.raise_on_decline and not endpoint.read_only:
                message = f"{endpoint.name}: transaction DECLINED: {reason}"
                raise DeclinedError(message, transaction_status="DECLINED", response_body=body, code=code)
            return body
        error: type[APIError] = APIError
        if code == _STILL_PROCESSING:
            error = StillProcessingError
        elif http_status >= 500:
            error = ServerError
        elif http_status in (401, 403):
            error = AuthenticationError
        elif code is not None and code.startswith("5"):
            error = InvalidRequestError
        logger.error("HTTP %s from %s: code=%s", http_status, endpoint.name, code)
        raise error(
            f"{endpoint.name} failed with HTTP {http_status}: {reason}",
            status=status or None,
            reason=reason,
            response_body=body,
            http_status=http_status,
            code=code,
        )

    def _delay_before_retry(self, endpoint: Endpoint, error: NuveiError, attempt: int) -> float | None:
        """Return how long to wait before trying again, or *None* to give up.

        A call that changes something is repeated only if it was never sent and carries an
        idempotency key. Nuvei does not document what a key does while the first request is
        still running, so a timeout is left to the caller.
        """
        if attempt >= self.max_retries or not isinstance(error, TransportError):
            return None
        if endpoint.read_only:
            retry = is_temporary(error)
        else:
            retry = endpoint.idempotent and isinstance(error, ConnectError)
        if not retry:
            return None
        delay = retry_delay(attempt)
        logger.warning("Retrying %s in %.1fs (%s)", endpoint.name, delay, type(error).__name__)
        return delay


class NuveiV2(_ClientBase):
    """**Beta.** Synchronous REST 2.0 client. Nuvei labels this API Beta too, so it can change in a minor release.

    Usage::

        from decimal import Decimal
        from nuvei.v2 import NuveiV2

        with NuveiV2(api_key="...", environment="test") as client:
            payment = client.payments.create({...})
            client.payments.refund(payment["paymentId"], {...})
    """

    def __init__(
        self,
        *,
        api_key: str | None = None,
        access_token: str | None = None,
        environment: str | Environment = NOT_GIVEN,
        base_url: str | None = None,
        timeout: float | httpx.Timeout | None = None,
        max_retries: int = 0,
        raise_on_decline: bool = False,
        url_details: UrlDefaults | None = None,
        http_client: httpx.Client | None = None,
    ) -> None:
        super().__init__(
            api_key, access_token, environment, base_url, timeout, max_retries, raise_on_decline, url_details
        )
        self._owns_http = http_client is None
        self._http = httpx.Client(timeout=self.timeout) if http_client is None else http_client
        self.payments = PaymentsService(self)
        self.accounts = AccountsService(self)
        self.orders = OrdersService(self)
        self.data = DataService(self)
        self.disputes = DisputesService(self)
        self.currency = CurrencyService(self)
        self.balances = BalancesService(self)
        self.apple_pay = ApplePayService(self)
        self.google_pay = GooglePayService(self)
        self.paypal = PayPalService(self)
        self.paze = PazeService(self)

    def _send(self, endpoint: Endpoint, **parts: Any) -> Any:
        request = self._build(self._http, endpoint, **parts)
        attempt = 0
        while True:
            try:
                return self._send_once(request, endpoint)
            except NuveiError as exc:
                exc.idempotency_key = request.headers.get("idempotency-key")
                delay = self._delay_before_retry(endpoint, exc, attempt)
                if delay is None:
                    raise
            time.sleep(delay)
            attempt += 1

    def _send_once(self, request: httpx.Request, endpoint: Endpoint) -> dict[str, Any]:
        try:
            response = self._http.send(request, follow_redirects=False)
        except httpx.HTTPError as exc:
            raise transport_error(exc, endpoint.name) from exc
        return self._read(response, endpoint)

    def close(self) -> None:
        """Close the connection pool, unless it came from ``http_client``."""
        if self._owns_http:
            self._http.close()

    def __enter__(self) -> NuveiV2:
        return self

    def __exit__(self, *args: Any) -> None:
        self.close()


class AsyncNuveiV2(_ClientBase):
    """**Beta.** Asynchronous REST 2.0 client. Same methods as :class:`NuveiV2`, awaited."""

    def __init__(
        self,
        *,
        api_key: str | None = None,
        access_token: str | None = None,
        environment: str | Environment = NOT_GIVEN,
        base_url: str | None = None,
        timeout: float | httpx.Timeout | None = None,
        max_retries: int = 0,
        raise_on_decline: bool = False,
        url_details: UrlDefaults | None = None,
        http_client: httpx.AsyncClient | None = None,
    ) -> None:
        super().__init__(
            api_key, access_token, environment, base_url, timeout, max_retries, raise_on_decline, url_details
        )
        self._owns_http = http_client is None
        self._http = httpx.AsyncClient(timeout=self.timeout) if http_client is None else http_client
        self.payments = AsyncPaymentsService(self)
        self.accounts = AsyncAccountsService(self)
        self.orders = AsyncOrdersService(self)
        self.data = AsyncDataService(self)
        self.disputes = AsyncDisputesService(self)
        self.currency = AsyncCurrencyService(self)
        self.balances = AsyncBalancesService(self)
        self.apple_pay = AsyncApplePayService(self)
        self.google_pay = AsyncGooglePayService(self)
        self.paypal = AsyncPayPalService(self)
        self.paze = AsyncPazeService(self)

    async def _send(self, endpoint: Endpoint, **parts: Any) -> Any:
        request = self._build(self._http, endpoint, **parts)
        attempt = 0
        while True:
            try:
                return await self._send_once(request, endpoint)
            except NuveiError as exc:
                exc.idempotency_key = request.headers.get("idempotency-key")
                delay = self._delay_before_retry(endpoint, exc, attempt)
                if delay is None:
                    raise
            await asyncio.sleep(delay)
            attempt += 1

    async def _send_once(self, request: httpx.Request, endpoint: Endpoint) -> dict[str, Any]:
        try:
            response = await self._http.send(request, follow_redirects=False)
        except httpx.HTTPError as exc:
            raise transport_error(exc, endpoint.name) from exc
        return self._read(response, endpoint)

    async def close(self) -> None:
        """Close the connection pool, unless it came from ``http_client``."""
        if self._owns_http:
            await self._http.aclose()

    async def __aenter__(self) -> AsyncNuveiV2:
        return self

    async def __aexit__(self, *args: Any) -> None:
        await self.close()
