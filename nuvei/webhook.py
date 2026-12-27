"""Webhook (DMN — Direct Merchant Notification) verification.

Nuvei sends DMN callbacks to your server after transaction events.
Each DMN includes an ``advanceResponseChecksum`` that you must verify
to ensure the notification is authentic and has not been tampered with.
"""

from __future__ import annotations

import hashlib
import hmac
import re
from collections.abc import Mapping
from typing import Any
from urllib.parse import parse_qsl

from .checksum import HashAlgorithm
from .exceptions import ChecksumError, ConfigurationError

_DIGEST_PATTERNS = {
    "sha256": re.compile(r"[0-9a-f]{64}"),
    "md5": re.compile(r"[0-9a-f]{32}"),
}

_DMN_CHECKSUM_FIELDS = [
    "totalAmount",
    "currency",
    "responseTimeStamp",
    "PPP_TransactionID",
    "Status",
    "productId",
]


def verify_webhook(
    params: Mapping[str, Any],
    merchant_secret_key: str,
    *,
    algorithm: HashAlgorithm = "sha256",
    raise_on_failure: bool = True,
) -> bool:
    """Verify the ``advanceResponseChecksum`` in a Nuvei payment or pre-deposit DMN.

    Nuvei computes the checksum over these values, in this order::

        merchantSecretKey + totalAmount + currency + responseTimeStamp
        + PPP_TransactionID + Status + productId

    Parameter names are matched case-insensitively, because Nuvei spells
    ``PPP_TransactionID`` in several ways. A parameter that appears more than
    once with different values fails verification.

    Args:
        params: The DMN parameters. Values may be strings or, as
            ``urllib.parse.parse_qs`` returns them, one-item lists.
        merchant_secret_key: Your merchant secret key.
        algorithm: Hash algorithm (``"sha256"`` or ``"md5"``).
        raise_on_failure: If *True*, raise :class:`ChecksumError` on mismatch.

    Returns:
        *True* if the checksum is valid.

    Raises:
        ChecksumError: If verification fails and *raise_on_failure* is *True*.
        ConfigurationError: If *algorithm* is not supported or the secret key is empty.
    """
    _require_secret(merchant_secret_key)
    received = _received_digest(params, "advanceResponseChecksum", ignore_case=True)
    values = [_single_value(params, field, ignore_case=True) for field in _DMN_CHECKSUM_FIELDS]
    candidates = [values]
    product_id = values[-1]
    if product_id and "+" in product_id:
        # Nuvei sends spaces in productId as "+", which some frameworks leave undecoded.
        candidates.append([*values[:-1], product_id.replace("+", " ")])

    is_valid = any(
        _digest_matches(received, [merchant_secret_key, *candidate], algorithm) for candidate in candidates
    )
    return _result(is_valid, received, "advanceResponseChecksum", raise_on_failure)


def verify_webhook_generic(
    params: Mapping[str, Any],
    merchant_secret_key: str,
    checksum_fields: list[str],
    *,
    checksum_param: str = "advanceResponseChecksum",
    algorithm: HashAlgorithm = "sha256",
    secret_position: str = "prefix",
    raise_on_failure: bool = True,
) -> bool:
    """Generic DMN verification with custom field ordering.

    Some DMN types use different field orderings. Use this function when you
    need to specify the exact concatenation order. Unlike :func:`verify_webhook`,
    parameter names are matched exactly.

    Args:
        params: The DMN callback parameters.
        merchant_secret_key: Your merchant secret key.
        checksum_fields: Ordered list of DMN parameter names to concatenate.
        checksum_param: Name of the checksum parameter in *params*.
        algorithm: Hash algorithm.
        secret_position: ``"prefix"`` or ``"suffix"`` — where to place the secret key.
        raise_on_failure: If *True*, raise on mismatch.

    Raises:
        ChecksumError: If verification fails and *raise_on_failure* is *True*.
        ConfigurationError: If *algorithm* or *secret_position* is not supported, or the secret key is empty.
    """
    _require_secret(merchant_secret_key)
    if secret_position not in ("prefix", "suffix"):
        raise ConfigurationError(f"Unknown secret_position {secret_position!r}; use 'prefix' or 'suffix'")

    received = _received_digest(params, checksum_param)
    values: list[str | None] = [_single_value(params, field) for field in checksum_fields]
    parts = [merchant_secret_key, *values] if secret_position == "prefix" else [*values, merchant_secret_key]
    return _result(_digest_matches(received, parts, algorithm), received, checksum_param, raise_on_failure)


def verify_event_webhook(body: bytes | str, checksum: str | None, merchant_secret_key: str) -> bool:
    """Verify a Control Panel event DMN, such as a chargeback, against its ``checksum`` header.

    Pass the request body exactly as it arrived. Parsing and re-encoding the JSON changes it.

    Args:
        body: The raw request body.
        checksum: The value of the ``checksum`` request header.
        merchant_secret_key: Your merchant secret key.

    Returns:
        *True* if the checksum is valid, and *False* for anything else Nuvei did not sign.

    Raises:
        ConfigurationError: If the secret key is empty.
    """
    _require_secret(merchant_secret_key)
    # Nuvei's text says to join the values, but its published digest is of the secret plus the whole JSON body.
    try:
        content = body.encode("utf-8") if isinstance(body, str) else body
        computed = hashlib.sha256(merchant_secret_key.encode("utf-8") + content).hexdigest()
        received = checksum.strip().lower().encode("ascii") if isinstance(checksum, str) else b""
    except (TypeError, ValueError):
        return False
    return hmac.compare_digest(computed.encode("ascii"), received)


def verify_withdrawal_webhook(body: bytes | str, merchant_secret_key: str) -> bool:
    """Verify the ``checksum`` in a withdrawal DMN.

    Pass the form body, or the query string, exactly as it arrived: Nuvei signs every
    ``name=value`` in the order it sent them, followed by the secret key.

    Args:
        body: The raw form body or query string.
        merchant_secret_key: Your merchant secret key.

    Returns:
        *True* if the checksum is valid, and *False* for anything else Nuvei did not sign.

    Raises:
        ConfigurationError: If the secret key is empty.
    """
    _require_secret(merchant_secret_key)
    received, pairs = _signed_form(body, "checksum")
    signed: list[str | None] = [f"{name}={value}" for name, value in pairs]
    return _digest_matches(received, [*signed, merchant_secret_key], "sha256")


def verify_subscription_webhook(
    body: bytes | str,
    merchant_secret_key: str,
    *,
    algorithm: HashAlgorithm = "sha256",
) -> bool:
    """Verify the ``responsechecksum`` in a DMN whose ``dmnType`` is ``subscription`` or ``subscriptionPayment``.

    Pass the form body, or the query string, exactly as it arrived: Nuvei signs every
    value in the order it sent them, followed by the secret key.

    Args:
        body: The raw form body or query string.
        merchant_secret_key: Your merchant secret key.
        algorithm: Hash algorithm (``"sha256"`` or ``"md5"``).

    Returns:
        *True* if the checksum is valid, and *False* for anything else Nuvei did not sign.

    Raises:
        ConfigurationError: If *algorithm* is not supported or the secret key is empty.
    """
    _require_secret(merchant_secret_key)
    received, pairs = _signed_form(body, "responsechecksum")
    signed: list[str | None] = [value for _, value in pairs]
    return _digest_matches(received, [*signed, merchant_secret_key], algorithm)


def _signed_form(body: bytes | str, checksum_param: str) -> tuple[str, list[tuple[str, str]]]:
    """Return the checksum in *body* and the other parameters in order, or ``""`` if it is malformed."""
    try:
        text = body if isinstance(body, str) else body.decode("ascii")
        pairs = parse_qsl(text, keep_blank_values=True, errors="strict")
    except (AttributeError, TypeError, ValueError):
        return "", []
    received = [value for name, value in pairs if name == checksum_param]
    if len(received) != 1:
        return "", []
    return received[0].strip().lower(), [pair for pair in pairs if pair[0] != checksum_param]


def _require_secret(merchant_secret_key: str) -> None:
    # Anyone can compute a checksum made with an empty secret.
    if not isinstance(merchant_secret_key, str) or not merchant_secret_key.strip():
        raise ConfigurationError("merchant_secret_key is empty")


def _single_value(params: Mapping[str, Any], name: str, *, ignore_case: bool = False) -> str | None:
    """Return the one value sent for *name*, ``""`` if absent, or *None* if it is ambiguous or malformed."""
    if not isinstance(params, Mapping):
        return None

    wanted = name.lower() if ignore_case else name
    found: set[str] = set()
    for key, value in params.items():
        if not isinstance(key, str) or (key.lower() if ignore_case else key) != wanted:
            continue
        for item in value if isinstance(value, (list, tuple)) else [value]:
            if item is not None and not isinstance(item, (str, int, float)):
                return None
            found.add("" if item is None else str(item))

    if len(found) > 1:
        return None
    return found.pop() if found else ""


def _received_digest(params: Mapping[str, Any], name: str, *, ignore_case: bool = False) -> str:
    return (_single_value(params, name, ignore_case=ignore_case) or "").strip().lower()


def _digest_matches(received: str, parts: list[str | None], algorithm: str) -> bool:
    pattern = _DIGEST_PATTERNS.get(algorithm)
    if pattern is None:
        raise ConfigurationError(f"Unknown algorithm {algorithm!r}; use 'sha256' or 'md5'")
    if not pattern.fullmatch(received) or None in parts:
        return False
    try:
        text = "".join(part for part in parts if part is not None).encode("utf-8")
    except UnicodeEncodeError:
        return False
    computed = hashlib.new(algorithm, text).hexdigest()
    return hmac.compare_digest(computed.encode("ascii"), received.encode("ascii"))


def _result(is_valid: bool, received: str, checksum_param: str, raise_on_failure: bool) -> bool:
    if is_valid or not raise_on_failure:
        return is_valid
    if not received:
        raise ChecksumError(f"No {checksum_param} found in DMN params")
    raise ChecksumError("DMN checksum verification failed")
