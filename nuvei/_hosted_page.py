"""Signed links to the pages Nuvei hosts: Payment Page, Cashier and the withdrawal page."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from typing import Any
from urllib.parse import urlencode

from .checksum import HashAlgorithm, calculate_checksum, checksum_text, json_ready
from .exceptions import ValidationError

# The only version that signs every field, and the only encoding that keeps names such as "José" intact.
_FIXED = {"version": "4.0.0", "encoding": "UTF-8"}

PAYMENT_PAGE_URLS = {
    "successUrl": "success_url",
    "failureUrl": "error_url",
    "pendingUrl": "pending_url",
    "backUrl": "back_url",
    "notificationUrl": "notify_url",
}
WITHDRAWAL_PAGE_URLS = {"successUrl": "successUrl", "failureUrl": "failUrl", "backUrl": "backUrl"}


@dataclass(frozen=True)
class HostedPage:
    """A signed request for a page hosted by Nuvei.

    Redirect the customer to :attr:`url`, or POST :attr:`fields` to :attr:`action` from a form.
    Send the fields as they are: a changed value or a different order breaks the signature.
    """

    action: str
    fields: dict[str, str] = field(repr=False)

    @property
    def url(self) -> str:
        """The page address with the fields in its query string."""
        return f"{self.action}?{urlencode(self.fields)}"


def _text(name: str, value: Any) -> str:
    if isinstance(value, (float, dict, list, tuple)):
        raise ValidationError(f"{name} cannot be a {type(value).__name__}; pass a string")
    text = checksum_text(json_ready(value, name), name)
    try:
        text.encode("utf-8")
    except UnicodeEncodeError:
        raise ValidationError(f"{name} contains text that cannot be sent as UTF-8") from None
    return text


def sign_page(
    action: str, params: Mapping[str, Any], *, secret_key: str, algorithm: HashAlgorithm
) -> HostedPage:
    """Sign *params* in the order given. Fields that are *None* are left out."""
    if "checksum" in params:
        raise ValidationError("checksum is added for you; do not pass it")
    for name, value in _FIXED.items():
        if params.get(name, value) != value:
            raise ValidationError(f"{name} must be {value}")
    fields = {name: _text(name, value) for name, value in {**params, **_FIXED}.items() if value is not None}
    fields["checksum"] = calculate_checksum([secret_key, *fields.values()], algorithm=algorithm)
    return HostedPage(action, fields)
