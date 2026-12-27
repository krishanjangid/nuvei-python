"""Nuvei REST API v1.0 SDK for Python. The REST API v2.0 (Beta) client is in ``nuvei.v2``.

Quickstart::

    from nuvei import Nuvei

    client = Nuvei(
        merchant_id="your_merchant_id",
        merchant_site_id="your_site_id",
        merchant_secret_key="your_secret_key",
        environment="test",  # or "prod"
    )

    # Get session token
    session = client.get_session_token()
    token = session["sessionToken"]

    # Open an order
    order = client.open_order(amount="10.00", currency="USD")

For async usage::

    from nuvei import AsyncNuvei

    async with AsyncNuvei(...) as client:
        session = await client.get_session_token()
"""

from __future__ import annotations

from typing import TYPE_CHECKING as _TYPE_CHECKING

from ._hosted_page import HostedPage
from .checksum import HashAlgorithm, calculate_checksum
from .client import AsyncNuvei, Nuvei, is_approved
from .config import Environment, ServerConfig
from .constants import deprecated_constant as _deprecated_constant
from .exceptions import (
    APIError,
    AuthenticationError,
    ChecksumError,
    ConfigurationError,
    ConnectError,
    DeclinedError,
    InvalidRequestError,
    InvalidResponseError,
    NuveiError,
    ServerError,
    SessionExpiredError,
    StillProcessingError,
    TransportError,
    UnknownOutcomeError,
    ValidationError,
)
from .webhook import (
    verify_event_webhook,
    verify_subscription_webhook,
    verify_webhook,
    verify_webhook_generic,
    verify_withdrawal_webhook,
)

__all__ = [
    # Clients
    "Nuvei",
    "AsyncNuvei",
    # Config
    "Environment",
    "ServerConfig",
    "HashAlgorithm",
    # Exceptions
    "NuveiError",
    "APIError",
    "AuthenticationError",
    "ChecksumError",
    "ConfigurationError",
    "ConnectError",
    "DeclinedError",
    "InvalidRequestError",
    "InvalidResponseError",
    "ServerError",
    "SessionExpiredError",
    "StillProcessingError",
    "TransportError",
    "UnknownOutcomeError",
    "ValidationError",
    # Hosted pages
    "HostedPage",
    # Webhooks
    "verify_event_webhook",
    "verify_subscription_webhook",
    "verify_webhook",
    "verify_webhook_generic",
    "verify_withdrawal_webhook",
    # Utilities
    "is_approved",
    "calculate_checksum",
    # Constants
    "COUNTRY_CODES",
    "CURRENCIES",
    "LOCALES",
]

__version__ = "1.4.1"

if _TYPE_CHECKING:
    from .constants import COUNTRY_CODES, CURRENCIES, LOCALES
else:

    def __getattr__(name: str) -> frozenset[str]:
        return _deprecated_constant(name, __name__, stacklevel=2)
