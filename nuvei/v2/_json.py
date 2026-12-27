"""JSON with exact decimals: amounts are JSON numbers in REST 2.0 and never pass through ``float``."""

from __future__ import annotations

import json
from decimal import Decimal
from typing import Any

from ..exceptions import ValidationError


def with_extra(body: Any, extra: Any, field: str = "extra_body") -> dict[str, Any]:
    """Return a copy of *body* with the fields of *extra* added at any depth. It never replaces a value."""
    if not isinstance(body, dict) or not isinstance(extra, dict):
        raise ValidationError(f"{field} can only add fields to an object")
    merged = dict(body)
    for key, value in extra.items():
        name = f"{field}.{key}"
        if key not in body:
            merged[key] = value
        elif isinstance(body[key], dict) and isinstance(value, dict):
            merged[key] = with_extra(body[key], value, name)
        else:
            raise ValidationError(f"{name} is already set in the request body")
    return merged


def dumps(value: Any, field: str = "body") -> str:
    if isinstance(value, float):
        raise ValidationError(f"{field} is a float; pass a Decimal or an int")
    if isinstance(value, Decimal):
        if not value.is_finite():
            raise ValidationError(f"{field} must be a finite number")
        return format(value, "f")
    if value is None or isinstance(value, (str, int)):
        return json.dumps(value)
    if isinstance(value, dict):
        for key in value:
            if not isinstance(key, str):
                raise ValidationError(f"{field} has a key that is not a string")
        return "{" + ",".join(f"{json.dumps(key)}:{dumps(item, f'{field}.{key}')}" for key, item in value.items()) + "}"
    if isinstance(value, (list, tuple)):
        return "[" + ",".join(dumps(item, field) for item in value) + "]"
    raise ValidationError(f"{field} cannot be sent as JSON ({type(value).__name__})")
