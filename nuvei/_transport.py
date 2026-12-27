"""HTTP rules shared by the REST 1.0 and REST 2.0 clients."""

from __future__ import annotations

import logging
import random
from typing import Any

import httpx

from .exceptions import ConfigurationError, ConnectError, InvalidResponseError, TransportError, UnknownOutcomeError

logger = logging.getLogger("nuvei")

DEFAULT_TIMEOUT = 30.0
_BODY_EXCERPT_LENGTH = 500
_NOT_SENT = (httpx.ConnectError, httpx.ConnectTimeout, httpx.PoolTimeout, httpx.ProxyError, httpx.UnsupportedProtocol)


def check_max_retries(value: int) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise ConfigurationError("max_retries must be 0 or a positive whole number")
    return value


def json_object(response: httpx.Response, **options: Any) -> dict[str, Any] | None:
    """Return the response body if it is a JSON object, otherwise *None*."""
    try:
        body = response.json(**options)
    except (ValueError, ArithmeticError, RecursionError):
        return None
    return body if isinstance(body, dict) else None


def invalid_response(
    response: httpx.Response, endpoint: str, problem: str = "did not contain a JSON object"
) -> InvalidResponseError:
    return InvalidResponseError(
        f"HTTP {response.status_code} from {endpoint} {problem}",
        http_status=response.status_code,
        body_excerpt=response.text[:_BODY_EXCERPT_LENGTH],
    )


def transport_error(exc: httpx.HTTPError, endpoint: str) -> TransportError:
    logger.error("Transport error calling %s: %s", endpoint, exc)
    if isinstance(exc, _NOT_SENT):
        return ConnectError(f"Could not connect to call {endpoint}: {exc}")
    return UnknownOutcomeError(f"No usable response from {endpoint}: {exc}")


def is_temporary(error: TransportError) -> bool:
    """Return whether a lookup that failed with *error* is worth sending again."""
    status = getattr(error, "http_status", None)
    return status is None or status >= 500


def retry_delay(attempt: int) -> float:
    return random.uniform(0.5, 1.0) * 2.0 ** min(attempt, 3)
