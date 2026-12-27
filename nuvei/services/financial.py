"""Financial operations — ``/settleTransaction``, ``/refundTransaction``,
``/voidTransaction``, ``/payout``, ``/getPayoutStatus``.
"""

from __future__ import annotations

from typing import Any

from .._endpoint import NOTIFICATION_URL, Endpoint, ResultT, Service

SETTLE_CHECKSUM_FIELDS = [
    "merchantId",
    "merchantSiteId",
    "clientRequestId",
    "clientUniqueId",
    "amount",
    "currency",
    "relatedTransactionId",
    "authCode",
    "descriptorMerchantName",
    "descriptorMerchantPhone",
    "comment",
    "urlDetails",
    "timeStamp",
    "secretKey",
]

REFUND_CHECKSUM_FIELDS = [
    "merchantId",
    "merchantSiteId",
    "clientRequestId",
    "clientUniqueId",
    "amount",
    "currency",
    "relatedTransactionId",
    "authCode",
    "comment",
    "urlDetails",
    "timeStamp",
    "secretKey",
]

VOID_CHECKSUM_FIELDS = [
    "merchantId",
    "merchantSiteId",
    "clientRequestId",
    "clientUniqueId",
    "amount",
    "currency",
    "relatedTransactionId",
    "authCode",
    "comment",
    "urlDetails",
    "timeStamp",
    "secretKey",
]

PAYOUT_CHECKSUM_FIELDS = [
    "merchantId",
    "merchantSiteId",
    "clientRequestId",
    "amount",
    "currency",
    "timeStamp",
    "secretKey",
]

PAYOUT_STATUS_CHECKSUM_FIELDS = [
    "merchantId",
    "merchantSiteId",
    "clientRequestId",
    "timeStamp",
    "secretKey",
]

SETTLE_TRANSACTION = Endpoint("settleTransaction", SETTLE_CHECKSUM_FIELDS, urls=NOTIFICATION_URL)
REFUND_TRANSACTION = Endpoint("refundTransaction", REFUND_CHECKSUM_FIELDS, urls=NOTIFICATION_URL)
VOID_TRANSACTION = Endpoint("voidTransaction", VOID_CHECKSUM_FIELDS, urls=NOTIFICATION_URL)
PAYOUT = Endpoint("payout", PAYOUT_CHECKSUM_FIELDS, urls=NOTIFICATION_URL)
GET_PAYOUT_STATUS = Endpoint("getPayoutStatus", PAYOUT_STATUS_CHECKSUM_FIELDS, read_only=True)


class FinancialService(Service[ResultT]):
    """Financial operations."""

    def settle_transaction(self, **kwargs: Any) -> ResultT:
        """Settle a previously authorized transaction (``/settleTransaction``).

        Supports full and partial settlements. For partial settlements, call
        multiple times with different ``amount`` values.

        Required kwargs:
            relatedTransactionId, amount, currency, authCode
        Optional:
            clientUniqueId, descriptorMerchantName, descriptorMerchantPhone,
            comment, urlDetails
        """
        return self._send(SETTLE_TRANSACTION, kwargs)

    def refund_transaction(self, **kwargs: Any) -> ResultT:
        """Refund a previously settled transaction (``/refundTransaction``).

        The sum of all partial refunds must not exceed the original sale amount.

        Required kwargs:
            relatedTransactionId, amount, currency, clientUniqueId
        Optional:
            authCode, comment, urlDetails
        """
        return self._send(REFUND_TRANSACTION, kwargs)

    def void_transaction(self, **kwargs: Any) -> ResultT:
        """Void a transaction before it is settled (``/voidTransaction``).

        Must be called during the window between submission and transmission
        to the processor.

        Required kwargs:
            relatedTransactionId, amount, currency
        Optional:
            authCode, comment, urlDetails, clientUniqueId
        """
        return self._send(VOID_TRANSACTION, kwargs)

    def payout(self, **kwargs: Any) -> ResultT:
        """Initiate a payout / credit to a payment method (``/payout``).

        Required kwargs:
            userTokenId, amount, currency, paymentOption or userPaymentOption
        Optional:
            clientUniqueId, comment, urlDetails, deviceDetails, userDetails,
            dynamicDescriptor
        """
        return self._send(PAYOUT, kwargs)

    def get_payout_status(self, **kwargs: Any) -> ResultT:
        """Retrieve the status of a payout (``/getPayoutStatus``).

        Required kwargs:
            clientRequestId (the original payout's clientRequestId)
        """
        return self._send(GET_PAYOUT_STATUS, kwargs)


AsyncFinancialService = FinancialService
