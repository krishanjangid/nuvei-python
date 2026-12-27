"""Verification of REST 2.0 webhooks."""

from __future__ import annotations

import base64
import hashlib
import hmac
import re
import time
from collections.abc import Mapping

from ..exceptions import ConfigurationError

_TIMESTAMP = re.compile(r"[0-9]{1,12}")


def verify_webhook(body: bytes | str, headers: Mapping[str, str], secret: str, *, tolerance: int = 300) -> bool:
    """**Beta.** Return whether Nuvei signed this REST 2.0 webhook.

    Pass the request body exactly as it arrived. Parsing and re-encoding the JSON changes it.
    If it refuses a genuine webhook, please report it at https://github.com/krishanjangid/nuvei-python/issues

    Args:
        body: The raw request body.
        headers: The request headers. Names are matched in any case.
        secret: The DMN key from REST 2.0 API Credentials in Nuvei's Control Panel. It is not the API key.
        tolerance: How many seconds old, or ahead of your clock, the webhook may be.
            Nuvei asks for a limit but does not suggest one.

    Raises:
        ConfigurationError: If *secret* is empty.
    """
    # Anyone can sign a webhook with an empty secret.
    if not isinstance(secret, str) or not secret.strip():
        raise ConfigurationError("The webhook secret is empty")
    timestamp = _header(headers, "x-authentication-timestamp")
    received = _header(headers, "x-authentication-digest")
    if not _TIMESTAMP.fullmatch(timestamp) or abs(time.time() - int(timestamp)) > tolerance:
        return False
    try:
        body_hash = hashlib.sha256(body.encode("utf-8") if isinstance(body, str) else body)
        key, digest = secret.encode("utf-8"), received.encode("ascii")
    except (TypeError, ValueError):
        return False
    # Nuvei does not say whether the hash is joined to the timestamp as bytes or as hex, so either is accepted.
    return any(
        [
            hmac.compare_digest(
                base64.b64encode(hmac.new(key, part + timestamp.encode(), hashlib.sha256).digest()), digest
            )
            for part in (body_hash.digest(), body_hash.hexdigest().encode())
        ]
    )


def _header(headers: Mapping[str, str], name: str) -> str:
    """Return the one value sent for *name*, or ``""`` if it is absent or sent with different values."""
    if not isinstance(headers, Mapping):
        return ""
    found = [value for key, value in headers.items() if isinstance(key, str) and key.lower() == name]
    if not found or not isinstance(found[0], str) or any(value != found[0] for value in found):
        return ""
    return found[0].strip()
