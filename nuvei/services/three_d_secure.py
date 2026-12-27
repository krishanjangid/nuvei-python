"""3D Secure services — ``/authorize3d``, ``/verify3d``, ``/dynamic3D``."""

from __future__ import annotations

from typing import Any

from .._endpoint import ALL_URLS, Endpoint, ResultT, Service

AUTHORIZE3D_CHECKSUM_FIELDS = [
    "merchantId",
    "merchantSiteId",
    "clientRequestId",
    "amount",
    "currency",
    "timeStamp",
    "secretKey",
]

DYNAMIC3D_CHECKSUM_FIELDS = [
    "merchantId",
    "merchantSiteId",
    "clientRequestId",
    "amount",
    "currency",
    "timeStamp",
    "secretKey",
]

AUTHORIZE3D = Endpoint("authorize3d", AUTHORIZE3D_CHECKSUM_FIELDS, urls=ALL_URLS)
VERIFY3D = Endpoint("verify3d")
DYNAMIC3D = Endpoint("dynamic3D", DYNAMIC3D_CHECKSUM_FIELDS)


class ThreeDSecureService(Service[ResultT]):
    """3D Secure operations.

    These endpoints authenticate the cardholder without taking a payment:
        1. ``initPayment`` → check if the card supports 3DS
        2. Perform 3DS fingerprinting (client-side iframe)
        3. ``authorize3d`` → authenticate; the issuer may ask for a challenge
        4. Run the challenge if ``transactionStatus`` is ``REDIRECT``
        5. ``verify3d`` → fetch the result after the challenge

    To authenticate and pay with Nuvei, call ``payment`` with a ``threeD`` block
    instead. It does not use ``authorize3d`` or ``verify3d``.

    For 3DS Method (fingerprinting), pass
    ``paymentOption.card.threeD.methodNotificationUrl`` in the ``initPayment`` call.
    """

    def authorize3d(self, **kwargs: Any) -> ResultT:
        """Authenticate the cardholder without taking a payment (``/authorize3d``).

        Called before any challenge. If ``transactionStatus`` is ``REDIRECT``,
        run the challenge and then call :meth:`verify3d`.

        Required kwargs:
            sessionToken, amount, currency, paymentOption (with ``card.threeD``),
            relatedTransactionId (from ``initPayment``), billingAddress, deviceDetails
        """
        return self._send(AUTHORIZE3D, kwargs)

    def verify3d(self, **kwargs: Any) -> ResultT:
        """Fetch the authentication result after a challenge (``/verify3d``).

        Required kwargs:
            sessionToken, amount, currency, paymentOption,
            relatedTransactionId (from ``authorize3d``), billingAddress, deviceDetails
        """
        return self._send(VERIFY3D, kwargs)

    def dynamic3d(self, **kwargs: Any) -> ResultT:
        """Legacy Dynamic 3D endpoint (``/dynamic3D``).

        Required kwargs:
            sessionToken, amount, currency, paymentOption
        Optional:
            isDynamic3D, dynamic3DMode
        """
        return self._send(DYNAMIC3D, kwargs)


AsyncThreeDSecureService = ThreeDSecureService
