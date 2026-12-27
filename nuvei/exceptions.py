"""Custom exception hierarchy for the Nuvei SDK."""

from __future__ import annotations

from typing import Any


class NuveiError(Exception):
    """Base exception for all Nuvei SDK errors.

    ``idempotency_key`` is the key a REST 2.0 request was sent with, if any. To try the
    request again without repeating it, send the same key within fifteen minutes.
    """

    idempotency_key: str | None = None

    def __init__(self, message: str, *, err_code: int = -1, details: Any = None) -> None:
        self.err_code = err_code
        self.details = details
        super().__init__(message)


class ValidationError(NuveiError):
    """Raised when request data fails schema validation before sending."""

    def __init__(self, message: str, *, errors: list[dict[str, Any]] | None = None) -> None:
        super().__init__(message, err_code=4001, details=errors)
        self.errors = errors or []


class ConfigurationError(NuveiError, ValueError):
    """Raised when the SDK is configured with a value it does not support."""


class APIError(NuveiError):
    """Raised when Nuvei rejects a request.

    ``err_code`` is Nuvei's ``errCode``, or -1 if the response had none.
    ``http_status`` is the HTTP status of the response.
    ``code`` is REST 2.0's error code, such as ``"5000.1001"``; REST 1.0 has none.
    """

    def __init__(
        self,
        message: str,
        *,
        err_code: int = -1,
        status: str | None = None,
        reason: str | None = None,
        response_body: dict[str, Any] | None = None,
        http_status: int | None = None,
        code: str | None = None,
    ) -> None:
        super().__init__(message, err_code=err_code, details=response_body)
        self.status = status
        self.reason = reason
        self.response_body = response_body
        self.http_status = http_status
        self.code = code


class AuthenticationError(APIError):
    """Raised when a session token cannot be created, or the credentials or checksum are wrong."""


class SessionExpiredError(APIError):
    """Raised when the session token has expired. Open a new session."""


class InvalidRequestError(APIError):
    """Raised when Nuvei finds the request, amount, currency or payment data missing or invalid."""


class DeclinedError(NuveiError):
    """Raised for a declined or failed transaction when the client has ``raise_on_decline=True``.

    ``transaction_status`` is ``"DECLINED"`` or ``"ERROR"``.
    ``code`` is REST 2.0's decline code, such as ``"1200.1150"``.
    """

    def __init__(
        self, message: str, *, transaction_status: str, response_body: dict[str, Any], code: str | None = None
    ) -> None:
        super().__init__(message, details=response_body)
        self.response_body = response_body
        self.transaction_status = transaction_status
        self.code = code
        self.gw_error_code = response_body.get("gwErrorCode")
        self.gw_error_reason = response_body.get("gwErrorReason")


class TransportError(NuveiError):
    """Raised when there is no usable response. See the two subclasses for what that means."""


class ConnectError(TransportError):
    """Raised when no connection was made. The request was not sent."""


class UnknownOutcomeError(TransportError):
    """Raised when the request may have been sent but there is no usable answer.

    Nuvei may have processed it. For a call that moves money, check the
    transaction's status before sending it again.
    """


class ServerError(UnknownOutcomeError, APIError):
    """Raised for an HTTP 5xx response without a Nuvei error in it."""


class StillProcessingError(UnknownOutcomeError, APIError):
    """Raised when REST 2.0 answers that the request is still being processed.

    The transaction can still go through, so do not send it again as a new one.
    """


class InvalidResponseError(UnknownOutcomeError):
    """Raised when the response body is not a JSON object with a status, e.g. a gateway error page.

    ``body_excerpt`` is kept out of the message so it does not reach logs by default.
    """

    def __init__(self, message: str, *, http_status: int, body_excerpt: str) -> None:
        super().__init__(message)
        self.http_status = http_status
        self.body_excerpt = body_excerpt


class ChecksumError(NuveiError):
    """Raised when a checksum verification fails (e.g. webhook DMN validation)."""
