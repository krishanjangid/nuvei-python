"""Google Pay domains — ``/registerGooglePayDomains``, ``/unregisterGooglePayDomains``,
``/getRegisteredGooglePayDomains``.
"""

from __future__ import annotations

from typing import Any

from .._endpoint import Endpoint, ResultT, Service

REGISTER_DOMAINS = Endpoint("registerGooglePayDomains", [
    "merchantId", "merchantSiteId", "clientRequestId", "domainNames",
    "agreedToGooglePayTermsAndConditions", "timeStamp", "secretKey",
])
UNREGISTER_DOMAINS = Endpoint("unregisterGooglePayDomains", [
    "merchantId", "merchantSiteId", "clientRequestId", "domainNames", "timeStamp", "secretKey",
])
GET_REGISTERED_DOMAINS = Endpoint("getRegisteredGooglePayDomains", [
    "merchantId", "merchantSiteId", "clientRequestId", "timeStamp", "secretKey",
], read_only=True)


class GooglePayService(Service[ResultT]):
    """Domains that may show the Google Pay button."""

    def register_domains(self, **kwargs: Any) -> ResultT:
        """Register web domains (``/registerGooglePayDomains``).

        The call can succeed while a domain fails: check ``status`` of each entry in ``domains``.

        Required kwargs:
            domainNames (list, without ``https://``),
            agreedToGooglePayTermsAndConditions (the string ``"true"``)
        """
        return self._send(REGISTER_DOMAINS, kwargs)

    def unregister_domains(self, **kwargs: Any) -> ResultT:
        """Remove registered web domains (``/unregisterGooglePayDomains``).

        Required kwargs:
            domainNames
        """
        return self._send(UNREGISTER_DOMAINS, kwargs)

    def get_registered_domains(self, **kwargs: Any) -> ResultT:
        """List the registered web domains (``/getRegisteredGooglePayDomains``)."""
        return self._send(GET_REGISTERED_DOMAINS, kwargs)
