"""Withdrawal requests, orders and net deposits — ``/ppp/api/withdrawal/``.

The signed fields are the ones Nuvei's sandbox accepts. Its reference says to sign every value sent.
"""

from __future__ import annotations

from typing import Any

from .._endpoint import Endpoint, ResultT, Service


def _signed(*fields: str) -> list[str]:
    return ["merchantId", "merchantSiteId", *fields, "timeStamp", "secretKey"]


def _within(parent: str, *fields: str) -> list[str]:
    return [f"{parent}.{field}" for field in fields]


def _dates(parent: str) -> list[str]:
    return _within(parent, "fromDate", "toDate")


def _amounts(parent: str) -> list[str]:
    return _within(parent, "fromAmount", "toAmount", "currency")


_USER_DETAILS = _within(
    "userDetails",
    "firstName",
    "lastName",
    "address",
    "phone",
    "zip",
    "city",
    "countryCode",
    "state",
    "email",
)
_DEVICE_DETAILS = _within("deviceDetails", "deviceType", "deviceName", "deviceOS", "browser", "ipAddress")
_ORDER_FILTERS = _signed(
    "userTokenId",
    "userId",
    "wdOrderId",
    "wdRequestId",
    "gwTrxId",
    "apmTrxId",
    "merchantWDOrderId",
    "merchantUniqueId",
    *_dates("dateRange"),
    "statusList",
    *_dates("requestDateRange"),
    *_amounts("requestAmountRange"),
    *_amounts("orderAmountRange"),
    *_dates("userRegistrationDateRange"),
    "requestStatusList",
    "requestPaymentMethod",
    *_within("numOfPMsRange", "from", "to"),
    *_within("netDepositRange", "from", "to"),
    "countryIsoList",
    "sortField",
    "sortOrder",
    "paymentMethodsList",
    "firstResult",
    "maxResults",
    "operatorName",
    *_within("wdRequestOrderCountRange", "from", "to"),
    "merchantSiteIds",
    *_dates("executionTimeRange"),
)

SUBMIT_REQUEST = Endpoint(
    "withdrawal/submitRequest",
    _signed(
        "userTokenId",
        "userId",
        "userPMId",
        *_USER_DETAILS,
        "amount",
        "currency",
        "merchantWDRequestId",
        "merchantUniqueId",
        "userAccountId",
        "customSiteName",
        *[f"customField{n}" for n in range(1, 16)],
        "successUrl",
        "failUrl",
        *_DEVICE_DETAILS,
    ),
)
APPROVE_REQUEST = Endpoint(
    "withdrawal/approveRequest",
    _signed(
        "wdRequestId",
        "merchantWDRequestId",
        "userAccountId",
        "operatorName",
        "comment",
        "successUrl",
        "failUrl",
    ),
)
CANCEL_REQUEST = Endpoint(
    "withdrawal/cancelRequest",
    _signed(
        "userTokenId",
        "wdRequestId",
        "merchantWDRequestId",
        "userAccountId",
    ),
)
DECLINE_REQUEST = Endpoint(
    "withdrawal/declineRequest",
    _signed(
        "wdRequestId",
        "merchantWDRequestId",
        "userAccountId",
        "operatorName",
        "comment",
    ),
)
SEAL_REQUEST = Endpoint(
    "withdrawal/sealRequest",
    _signed(
        "wdRequestId",
        "merchantWDRequestId",
        "userAccountId",
        "operatorName",
        "comment",
    ),
)
GET_REQUESTS = Endpoint(
    "withdrawal/getRequests",
    _signed(
        "wdRequestOrderCount",
        "userTokenId",
        "userId",
        "wdRequestId",
        "merchantWDRequestId",
        "merchantUniqueId",
        *_dates("dateRange"),
        "statusList",
        "stateList",
        "paymentMethodsList",
        "countryIsoList",
        *_amounts("amountRange"),
        *_dates("userRegistrationDateRange"),
        "sortField",
        "sortOrder",
        "firstResult",
        "maxResults",
        "operatorName",
        *_within("wdRequestOrderCountRange", "from", "to"),
        "merchantSiteIds",
    ),
    read_only=True,
)
GET_CANDIDATES_FOR_REFUND = Endpoint("withdrawal/getCandidatesForRefund", _signed("wdRequestId"), read_only=True)

PLACE_ORDER = Endpoint(
    "withdrawal/placeWithdrawalOrder",
    _signed(
        "wdRequestId",
        "merchantWDRequestId",
        "merchantWDOrderId",
        "merchantUniqueId",
        "userPMId",
        "amount",
        "currency",
        "settlementType",
        "gwRelatedTransactionId",
        "userAccountId",
        "operatorName",
        "comment",
        "successUrl",
        "failUrl",
    ),
)
SETTLE_ORDER = Endpoint(
    "withdrawal/settleWithdrawalOrder",
    _signed(
        "wdOrderId",
        "merchantWDOrderId",
        "userAccountId",
        "triggerAutoSeal",
        "operatorName",
        "comment",
    ),
)
SETTLE_ORDERS = Endpoint("withdrawal/settleOrdersInBatch", _signed("wdOrderIds", "operatorName", "comment"))
DELETE_ORDER = Endpoint(
    "withdrawal/deleteWithdrawalOrder",
    _signed(
        "wdOrderId",
        "merchantWDOrderId",
        "userAccountId",
        "triggerAutoSeal",
        "operatorName",
        "comment",
    ),
)
UPDATE_ORDERS = Endpoint(
    "withdrawal/updateOrdersDetails",
    _signed(
        "wdOrderIds",
        "operatorName",
        "details.executionTime",
    ),
)
GET_ORDERS = Endpoint("withdrawal/getOrders", _ORDER_FILTERS, read_only=True)
GET_ORDER_IDS = Endpoint("withdrawal/getOrderIds", _ORDER_FILTERS, read_only=True)

GET_NET_DEPOSITS = Endpoint("withdrawal/getNetDeposits", _signed("userTokenId", "currency", "userPMId"), read_only=True)
GET_PAYMENT_METHOD_NET_DEPOSITS = Endpoint(
    "withdrawal/getUserPaymentMethodNetDeposits",
    _signed(
        "userTokenId",
        "currency",
        "userPMId",
    ),
    read_only=True,
)
UPDATE_NET_DEPOSIT = Endpoint(
    "withdrawal/updateNetDepositValue",
    _signed(
        "userTokenId",
        "userPMId",
        "amount",
        "movementType",
        "currency",
    ),
)


class WithdrawalService(Service[ResultT]):
    """Customers' requests to withdraw money, and the orders that pay them out.

    ``userPMId`` is the ``userPaymentOptionId`` of a saved payment method. Dates are ``yyyyMMdd`` or ``yyyyMMddHHmm``.
    """

    def submit_request(self, **kwargs: Any) -> ResultT:
        """Create a withdrawal request (``/submitRequest``).

        Required kwargs:
            userTokenId, userPMId, amount, currency, merchantWDRequestId, merchantUniqueId
        Optional kwargs:
            userId, userDetails, deviceDetails, userAccountId, customSiteName, customField1 to customField15,
            successUrl, failUrl
        """
        return self._send(SUBMIT_REQUEST, kwargs)

    def approve_request(self, **kwargs: Any) -> ResultT:
        """Approve a request and pay the customer (``/approveRequest``).

        If Nuvei set your account to "double message" mode, the money moves only after :meth:`settle_order`.

        Required kwargs:
            wdRequestId, merchantWDRequestId
        Optional kwargs:
            userAccountId, operatorName, comment, successUrl, failUrl
        """
        return self._send(APPROVE_REQUEST, kwargs)

    def cancel_request(self, **kwargs: Any) -> ResultT:
        """Cancel a request for the customer (``/cancelRequest``).

        Required kwargs:
            userTokenId, wdRequestId, merchantWDRequestId
        Optional kwargs:
            userAccountId
        """
        return self._send(CANCEL_REQUEST, kwargs)

    def decline_request(self, **kwargs: Any) -> ResultT:
        """Decline a request (``/declineRequest``).

        Required kwargs:
            wdRequestId, merchantWDRequestId
        Optional kwargs:
            userAccountId, operatorName, comment
        """
        return self._send(DECLINE_REQUEST, kwargs)

    def seal_request(self, **kwargs: Any) -> ResultT:
        """Close a request that was paid out only in part (``/sealRequest``).

        Required kwargs:
            wdRequestId, merchantWDRequestId
        Optional kwargs:
            userAccountId, operatorName, comment
        """
        return self._send(SEAL_REQUEST, kwargs)

    def get_requests(self, **kwargs: Any) -> ResultT:
        """List a customer's withdrawal requests (``/getRequests``).

        Optional kwargs:
            userTokenId, userId, wdRequestId, merchantWDRequestId, merchantUniqueId, wdRequestOrderCount,
            dateRange, statusList, stateList, paymentMethodsList, countryIsoList,
            amountRange (fromAmount, toAmount, ``currency`` in lower case), userRegistrationDateRange, sortField,
            sortOrder, firstResult, maxResults, operatorName, wdRequestOrderCountRange, merchantSiteIds
        """
        return self._send(GET_REQUESTS, kwargs)

    def get_candidates_for_refund(self, **kwargs: Any) -> ResultT:
        """List the deposits a withdrawal request can be refunded to (``/getCandidatesForRefund``).

        Required kwargs:
            wdRequestId
        """
        return self._send(GET_CANDIDATES_FOR_REFUND, kwargs)

    def place_order(self, **kwargs: Any) -> ResultT:
        """Pay out part of a request to one payment method (``/placeWithdrawalOrder``).

        Required kwargs:
            wdRequestId, merchantWDRequestId, merchantUniqueId, userPMId, amount, currency,
            settlementType (``"0"`` for a withdrawal, ``"1"`` for a refund),
            gwRelatedTransactionId (for a refund)
        Optional kwargs:
            merchantWDOrderId, userAccountId, operatorName, comment, successUrl, failUrl
        """
        return self._send(PLACE_ORDER, kwargs)

    def settle_order(self, **kwargs: Any) -> ResultT:
        """Settle one order (``/settleWithdrawalOrder``).

        Required kwargs:
            wdOrderId
        Optional kwargs:
            merchantWDOrderId, userAccountId, triggerAutoSeal, operatorName, comment
        """
        return self._send(SETTLE_ORDER, kwargs)

    def settle_orders(self, **kwargs: Any) -> ResultT:
        """Settle several orders (``/settleOrdersInBatch``).

        Nuvei also answers ``SUCCESS`` for orders that do not exist, so check them with :meth:`get_orders`.

        Required kwargs:
            wdOrderIds (list)
        Optional kwargs:
            operatorName, comment
        """
        return self._send(SETTLE_ORDERS, kwargs)

    def delete_order(self, **kwargs: Any) -> ResultT:
        """Delete an order (``/deleteWithdrawalOrder``).

        Required kwargs:
            wdOrderId
        Optional kwargs:
            merchantWDOrderId, userAccountId, triggerAutoSeal, operatorName, comment
        """
        return self._send(DELETE_ORDER, kwargs)

    def update_orders(self, **kwargs: Any) -> ResultT:
        """Change when orders are carried out (``/updateOrdersDetails``).

        Nuvei also answers ``SUCCESS`` for orders that do not exist.

        Required kwargs:
            wdOrderIds (list), details (executionTime)
        Optional kwargs:
            operatorName
        """
        return self._send(UPDATE_ORDERS, kwargs)

    def get_orders(self, **kwargs: Any) -> ResultT:
        """List a customer's withdrawal orders (``/getOrders``).

        Optional kwargs:
            userTokenId, userId, wdOrderId, wdRequestId, gwTrxId, apmTrxId, merchantWDOrderId, merchantUniqueId,
            dateRange, statusList, requestDateRange, requestAmountRange, orderAmountRange,
            userRegistrationDateRange, requestStatusList, requestPaymentMethod, numOfPMsRange (from, to),
            netDepositRange (from, to), countryIsoList, sortField, sortOrder, paymentMethodsList, firstResult,
            maxResults, operatorName, wdRequestOrderCountRange, merchantSiteIds, executionTimeRange
        """
        return self._send(GET_ORDERS, kwargs)

    def get_order_ids(self, **kwargs: Any) -> ResultT:
        """List the IDs of withdrawal orders (``/getOrderIds``). Takes the filters of :meth:`get_orders`."""
        return self._send(GET_ORDER_IDS, kwargs)

    def get_net_deposits(self, **kwargs: Any) -> ResultT:
        """Get a customer's net deposits (``/getNetDeposits``).

        Required kwargs:
            userTokenId, currency, userPMId
        """
        return self._send(GET_NET_DEPOSITS, kwargs)

    def get_payment_method_net_deposits(self, **kwargs: Any) -> ResultT:
        """Get the net deposits of one payment method (``/getUserPaymentMethodNetDeposits``).

        Required kwargs:
            userTokenId, currency, userPMId
        Optional kwargs:
            country
        """
        return self._send(GET_PAYMENT_METHOD_NET_DEPOSITS, kwargs)

    def update_net_deposit(self, **kwargs: Any) -> ResultT:
        """Add to a customer's net deposit (``/updateNetDepositValue``).

        Required kwargs:
            userTokenId, userPMId, amount, currency,
            movementType (``"1"`` deposit, ``"2"`` manual deposit, ``"3"`` manual withdrawal, ``"4"`` withdrawal order)
        """
        return self._send(UPDATE_NET_DEPOSIT, kwargs)
