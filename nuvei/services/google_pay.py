"""Google Pay — ``/registerGooglePayDomains``, ``/unregisterGooglePayDomains``,
``/getRegisteredGooglePayDomains``, ``/googlePayMerchantInfoJwt``.
"""

from __future__ import annotations

from typing import Any

from .._endpoint import Endpoint, ResultT, Service

REGISTER_DOMAINS = Endpoint(
    "registerGooglePayDomains",
    [
        "merchantId",
        "merchantSiteId",
        "clientRequestId",
        "domainNames",
        "agreedToGooglePayTermsAndConditions",
        "timeStamp",
        "secretKey",
    ],
)
UNREGISTER_DOMAINS = Endpoint(
    "unregisterGooglePayDomains",
    [
        "merchantId",
        "merchantSiteId",
        "clientRequestId",
        "domainNames",
        "timeStamp",
        "secretKey",
    ],
)
GET_REGISTERED_DOMAINS = Endpoint(
    "getRegisteredGooglePayDomains",
    [
        "merchantId",
        "merchantSiteId",
        "clientRequestId",
        "timeStamp",
        "secretKey",
    ],
    read_only=True,
)
GET_MERCHANT_INFO = Endpoint("googlePayMerchantInfoJwt", credentials=False, read_only=True, method="GET")


class GooglePayService(Service[ResultT]):
    """Domains that may show the Google Pay button, and the ``merchantInfo`` they need."""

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

    def get_merchant_info(self, **kwargs: Any) -> ResultT:
        """Get ``merchantInfo`` for Google Pay's ``PaymentDataRequest`` (``/googlePayMerchantInfoJwt``).

        Pay with the same session token. It is sent in the URL, which ``httpx`` logs at INFO level.

        Required kwargs:
            merchantOrigin (a registered domain, without ``https://``), sessionToken
        """
        return self._send(GET_MERCHANT_INFO, kwargs)
