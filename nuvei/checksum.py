"""SHA-256 / MD5 checksum calculation for Nuvei API authentication."""

from __future__ import annotations

import hashlib
import math
import warnings
from collections.abc import Sequence
from decimal import Decimal
from typing import Any, Literal

from .exceptions import ValidationError

HashAlgorithm = Literal["sha256", "md5"]


def calculate_checksum(
    values: Sequence[str],
    algorithm: HashAlgorithm = "sha256",
) -> str:
    """Concatenate *values* with no separator and return the hex digest.

    Args:
        values: Ordered field values to concatenate.
        algorithm: ``"sha256"`` (default) or ``"md5"``.
    """
    raw = "".join(str(v) for v in values)
    return hashlib.new(algorithm, raw.encode("utf-8")).hexdigest()


def json_ready(value: Any, field: str = "") -> Any:
    """Return *value* with every ``Decimal`` as a plain string, so it is signed exactly as it is sent."""
    if isinstance(value, float) and not math.isfinite(value):
        raise ValidationError(f"{field} must be a finite number")
    if isinstance(value, Decimal):
        if not value.is_finite():
            raise ValidationError(f"{field} must be a finite number")
        return format(value, "f")
    if isinstance(value, dict):
        return {key: json_ready(item, str(key)) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [json_ready(item, field) for item in value]
    return value


def checksum_text(value: Any, field: str) -> str:
    """Return the text *value* contributes to a checksum: nested values are joined in the order sent."""
    if value is None:
        return ""
    if isinstance(value, str):
        return value
    if isinstance(value, dict):
        return "".join(checksum_text(item, f"{field}.{key}") for key, item in value.items())
    if isinstance(value, (list, tuple)):
        return "".join(checksum_text(item, field) for item in value)
    if isinstance(value, float):
        warnings.warn(
            f"{field} is a float; pass a str or Decimal. Floats will be rejected in 2.0.0",
            DeprecationWarning,
            stacklevel=2,
        )
        return str(value)
    if isinstance(value, (int, Decimal)) and not isinstance(value, bool):
        return format(value, "d" if isinstance(value, int) else "f")
    raise ValidationError(f"{field} is part of the checksum and cannot be a {type(value).__name__}; pass a string")


def build_checksum_string(
    data: dict[str, Any],
    fields: Sequence[str],
    *,
    merchant_secret_key: str,
    self_data: dict[str, Any] | None = None,
) -> str:
    """Build the concatenated string for checksum hashing.

    For each field in *fields*, the value is taken from *data* first,
    then from *self_data* (merchant-level defaults), falling back to ``""``.
    The special key ``"secretKey"`` is resolved to *merchant_secret_key*.
    ``"a.b"`` means the value of ``b`` inside ``a``.
    For ``"urlDetails"``, the success, failure, pending and notification URLs are used in that order.
    For ``"billingAddress"``, sub-fields are concatenated in Nuvei's prescribed order.
    """
    self_data = self_data or {}
    parts: list[str] = []

    for field in fields:
        if field == "secretKey":
            parts.append(merchant_secret_key)
            continue

        parent, _, child = field.partition(".")
        value = data.get(parent, self_data.get(parent, ""))
        if child:
            value = value.get(child) if isinstance(value, dict) else None

        if field == "urlDetails" and isinstance(value, dict):
            # Nuvei's order is fixed whatever order they are sent in, and it does not sign backUrl.
            value = {f: value.get(f) for f in ("successUrl", "failureUrl", "pendingUrl", "notificationUrl")}
        elif field == "billingAddress" and isinstance(value, dict):
            ba_fields = [
                "firstName",
                "lastName",
                "address",
                "phone",
                "zip",
                "city",
                "countryCode",
                "state",
                "email",
                "county",
            ]
            value = {f: value.get(f) for f in ba_fields}

        parts.append(checksum_text(value, field))

    return "".join(parts)
