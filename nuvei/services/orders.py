"""Order management — ``/openOrder``, ``/updateOrder``, ``/getOrderDetails``."""

from __future__ import annotations

from typing import Any

from .._endpoint import ALL_URLS, Endpoint, ResultT, Service

ORDER_CHECKSUM_FIELDS = [
    "merchantId",
    "merchantSiteId",
    "clientRequestId",
    "amount",
    "currency",
    "timeStamp",
    "secretKey",
]

ORDER_DETAILS_CHECKSUM_FIELDS = [
    "merchantId",
    "merchantSiteId",
    "clientRequestId",
    "timeStamp",
    "secretKey",
]

OPEN_ORDER = Endpoint("openOrder", ORDER_CHECKSUM_FIELDS, urls=ALL_URLS)
UPDATE_ORDER = Endpoint("updateOrder", ORDER_CHECKSUM_FIELDS)
GET_ORDER_DETAILS = Endpoint("getOrderDetails", ORDER_DETAILS_CHECKSUM_FIELDS, read_only=True)


class OrderService(Service[ResultT]):
    """Order operations."""

    def open_order(self, **kwargs: Any) -> ResultT:
        """Open a new order session (``/openOrder``).

        Creates an authenticated order context and returns a ``sessionToken``
        that must be used for subsequent payment calls.

        Required kwargs:
            amount, currency
        Optional:
            userTokenId, clientUniqueId, dynamicDescriptor, merchantDetails,
            amountDetails, items, deviceDetails, userDetails,
            shippingAddress, billingAddress, addendums, urlDetails
        """
        return self._send(OPEN_ORDER, kwargs)

    def update_order(self, **kwargs: Any) -> ResultT:
        """Update an existing open order (``/updateOrder``).

        Required kwargs:
            sessionToken, amount, currency
        """
        return self._send(UPDATE_ORDER, kwargs)

    def get_order_details(self, **kwargs: Any) -> ResultT:
        """Retrieve details for an order (``/getOrderDetails``).

        Required kwargs:
            sessionToken, orderId (both from ``openOrder``)
        """
        return self._send(GET_ORDER_DETAILS, kwargs)


AsyncOrderService = OrderService
