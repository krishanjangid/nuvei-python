"""Environment configuration and API endpoint resolution."""

from __future__ import annotations

import warnings
from enum import Enum
from typing import cast
from urllib.parse import urlsplit

from .exceptions import ConfigurationError


class Environment(str, Enum):
    PRODUCTION = "prod"
    TEST = "test"
    INTEGRATION = "int"
    QA = "qa"


# Not None: an environment variable that is not set must not mean production.
NOT_GIVEN = cast(Environment, object())

_BASE_URLS: dict[str, str] = {
    Environment.PRODUCTION: "https://secure.safecharge.com",
    Environment.TEST: "https://ppp-test.nuvei.com",
    Environment.INTEGRATION: "https://ppp-test.nuvei.com",
    Environment.QA: "https://apmtest.gate2shop.com",
}

API_PATH = "/ppp/api/v1"
_WITHDRAWAL = "withdrawal/"
_LOCAL_HOSTS = ("localhost", "127.0.0.1", "::1")


def environment_or_default(environment: str | Environment) -> str | Environment:
    """Return *environment*, or production with a warning if it was left out."""
    if environment is not NOT_GIVEN:
        return environment
    # Level 4 is the line that creates the client: this function, the base class and the client class come first.
    warnings.warn(
        "No environment was given, so this client uses production. environment will be required in 2.0.0; "
        "pass 'prod' or 'test'",
        DeprecationWarning,
        stacklevel=4,
    )
    return Environment.PRODUCTION


def check_base_url(base_url: str) -> str:
    """Return *base_url* without a trailing slash. Card data must not travel over plain HTTP."""
    try:
        parts = urlsplit(base_url)
        host = parts.hostname
    except (AttributeError, TypeError, ValueError):
        host = None
    if not host or not isinstance(base_url, str):
        raise ConfigurationError("base_url must be a full URL such as 'https://example.com'")
    if parts.scheme != "https" and not (parts.scheme == "http" and host in _LOCAL_HOSTS):
        raise ConfigurationError("base_url must use https unless it points to this machine")
    if parts.query or parts.fragment or parts.username:
        raise ConfigurationError("base_url must not contain credentials, a query or a fragment")
    return base_url.rstrip("/")


class ServerConfig:
    """Resolves the correct Nuvei API base URL for a given environment."""

    __slots__ = ("environment", "base_url")

    def __init__(
        self, environment: str | Environment = Environment.PRODUCTION, *, base_url: str | None = None
    ) -> None:
        try:
            self.environment = Environment(environment.lower())
        except (AttributeError, ValueError):
            supported = ", ".join(repr(e.value) for e in Environment)
            raise ConfigurationError(f"Unknown environment {environment!r}; use one of {supported}") from None
        self.base_url = _BASE_URLS[self.environment] if base_url is None else check_base_url(base_url)

    @property
    def api_url(self) -> str:
        return f"{self.base_url}{API_PATH}"

    def endpoint(self, service: str) -> str:
        """Return the full URL for an API endpoint (e.g. 'payment' → '.../payment.do')."""
        if service.startswith(_WITHDRAWAL):
            return f"{self.base_url}/ppp/api/{service}.do"
        return f"{self.api_url}/{service}.do"
