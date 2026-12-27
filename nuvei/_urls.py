"""Default ``urlDetails``, set once on a client."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any, Optional

from .exceptions import ConfigurationError

UrlDefaults = Mapping[str, Optional[str]]


def check_url_details(urls: UrlDefaults | None, names: Sequence[str]) -> dict[str, str]:
    """Return the URLs that are set. *None* is skipped, so an unset environment variable can be passed as it is."""
    if urls is None:
        return {}
    if not isinstance(urls, Mapping):
        raise ConfigurationError("url_details must be a dict")
    for name, url in urls.items():
        if name not in names:
            raise ConfigurationError(f"Unknown url_details field {name!r}; use one of {', '.join(names)}")
        if url is not None and (not isinstance(url, str) or not url.strip()):
            raise ConfigurationError(f"url_details {name} must be a URL or None")
    return {name: url for name, url in urls.items() if url is not None}


def with_default_urls(body: dict[str, Any], defaults: dict[str, str]) -> dict[str, Any]:
    """Return *body* with *defaults* in its ``urlDetails``. The URLs already there win."""
    given = body.get("urlDetails", {})
    if not defaults or not isinstance(given, dict):
        return body
    return {**body, "urlDetails": {**defaults, **given}}
