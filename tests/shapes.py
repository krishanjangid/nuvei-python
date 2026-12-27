"""Compare JSON with the TypedDicts in ``nuvei.types``. Problems name fields and types, never values."""

from __future__ import annotations

from decimal import Decimal
from typing import Any

from nuvei import types

SCALARS: dict[str, tuple[type, ...]] = {
    "str": (str,),
    "int": (int,),
    "bool": (bool,),
    "Amount": (str, Decimal),
    "Any": (object,),
    "dict[str, Any]": (dict,),
}


def type_name(endpoint: str, suffix: str) -> str:
    return "".join(part[0].upper() + part[1:] for part in endpoint.split("/")) + suffix


def problems(value: Any, annotation: str, path: str = "") -> list[str]:
    """Return what is wrong with *value*, or an empty list if it matches *annotation*."""
    found = [_problems(value, option, path) for option in annotation.split(" | ")]
    return min(found, key=len)


def _problems(value: Any, option: str, path: str) -> list[str]:
    if option in SCALARS:
        right = isinstance(value, SCALARS[option]) and not (isinstance(value, bool) and option == "int")
        return [] if right else [f"{path}: {type(value).__name__} instead of {option}"]
    if option.startswith("list["):
        if not isinstance(value, list):
            return [f"{path}: {type(value).__name__} instead of a list"]
        return [problem for item in value for problem in problems(item, option[5:-1], f"{path}[]")]
    if not isinstance(value, dict):
        return [f"{path}: {type(value).__name__} instead of {option}"]
    shape = getattr(types, option)
    fields = {
        name: hint.__name__ if isinstance(hint, type) else hint.__forward_arg__
        for name, hint in shape.__annotations__.items()
    }
    found = [f"{path}.{name}: missing" for name in shape.__required_keys__ - value.keys()]
    for name, item in value.items():
        if name not in fields:
            found.append(f"{path}.{name}: not in {option} ({type(item).__name__})")
        elif item is not None:
            found += problems(item, fields[name], f"{path}.{name}")
    return found
