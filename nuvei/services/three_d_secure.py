"""3D Secure services — ``/authorize3d``, ``/verify3d``, ``/dynamic3D``."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from ..client import AsyncNuvei, Nuvei

AUTHORIZE3D_CHECKSUM_FIELDS = [
    "merchantId", "merchantSiteId", "clientRequestId",
    "amount", "currency", "timeStamp", "secretKey",
]

DYNAMIC3D_CHECKSUM_FIELDS = [
    "merchantId", "merchantSiteId", "clientRequestId",
    "amount", "currency", "timeStamp", "secretKey",
]


class ThreeDSecureService:
    """Synchronous 3D Secure operations.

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

    def __init__(self, client: Nuvei) -> None:
        self._client = client

    def authorize3d(self, **kwargs: Any) -> dict[str, Any]:
        """Authenticate the cardholder without taking a payment (``/authorize3d``).

        Called before any challenge. If ``transactionStatus`` is ``REDIRECT``,
        run the challenge and then call :meth:`verify3d`.

        Required kwargs:
            sessionToken, amount, currency, paymentOption (with ``card.threeD``),
            relatedTransactionId (from ``initPayment``), billingAddress, deviceDetails
        """
        data: dict[str, Any] = {**kwargs}
        data = self._client._sign(data, AUTHORIZE3D_CHECKSUM_FIELDS)
        return self._client.request("authorize3d", data)

    def verify3d(self, **kwargs: Any) -> dict[str, Any]:
        """Fetch the authentication result after a challenge (``/verify3d``).

        Required kwargs:
            sessionToken, amount, currency, paymentOption,
            relatedTransactionId (from ``authorize3d``), billingAddress, deviceDetails
        """
        data: dict[str, Any] = {**kwargs}
        data = self._client._inject_credentials(data)
        return self._client.request("verify3d", data)

    def dynamic3d(self, **kwargs: Any) -> dict[str, Any]:
        """Legacy Dynamic 3D endpoint (``/dynamic3D``).

        Required kwargs:
            sessionToken, amount, currency, paymentOption
        Optional:
            isDynamic3D, dynamic3DMode
        """
        data: dict[str, Any] = {**kwargs}
        data = self._client._sign(data, DYNAMIC3D_CHECKSUM_FIELDS)
        return self._client.request("dynamic3D", data)


class AsyncThreeDSecureService:
    """Asynchronous 3D Secure operations."""

    def __init__(self, client: AsyncNuvei) -> None:
        self._client = client

    async def authorize3d(self, **kwargs: Any) -> dict[str, Any]:
        data: dict[str, Any] = {**kwargs}
        data = self._client._sign(data, AUTHORIZE3D_CHECKSUM_FIELDS)
        return await self._client.request("authorize3d", data)

    async def verify3d(self, **kwargs: Any) -> dict[str, Any]:
        data: dict[str, Any] = {**kwargs}
        data = self._client._inject_credentials(data)
        return await self._client.request("verify3d", data)

    async def dynamic3d(self, **kwargs: Any) -> dict[str, Any]:
        data: dict[str, Any] = {**kwargs}
        data = self._client._sign(data, DYNAMIC3D_CHECKSUM_FIELDS)
        return await self._client.request("dynamic3D", data)
