"""Payment services — ``/payment``, ``/paymentCC``, ``/paymentAPM``, ``/initPayment``,
``/accountCapture``, ``/getMcpRates``, ``/getDccDetails``, ``/getPaymentStatus``, ``/getCardDetails``.
"""

from __future__ import annotations

from typing import Any

from .._endpoint import ALL_URLS, Endpoint, ResultT, Service

PAYMENT_CHECKSUM_FIELDS = [
    "merchantId",
    "merchantSiteId",
    "clientRequestId",
    "amount",
    "currency",
    "timeStamp",
    "secretKey",
]

PAYMENT = Endpoint("payment", PAYMENT_CHECKSUM_FIELDS, urls=ALL_URLS)
PAYMENT_CC = Endpoint("paymentCC", PAYMENT_CHECKSUM_FIELDS)
PAYMENT_APM = Endpoint("paymentAPM", PAYMENT_CHECKSUM_FIELDS)
INIT_PAYMENT = Endpoint("initPayment", PAYMENT_CHECKSUM_FIELDS, urls=ALL_URLS)
GET_PAYMENT_STATUS = Endpoint("getPaymentStatus", read_only=True)
ACCOUNT_CAPTURE = Endpoint("accountCapture", urls=ALL_URLS)
GET_MCP_RATES = Endpoint("getMcpRates", read_only=True)
GET_DCC_DETAILS = Endpoint("getDccDetails", read_only=True)

GET_TRANSACTION_DETAILS = Endpoint(
    "getTransactionDetails",
    [
        "merchantId",
        "merchantSiteId",
        "transactionId",
        "clientUniqueId",
        "timeStamp",
        "secretKey",
    ],
    read_only=True,
)
P2P_PAYMENT = Endpoint(
    "p2pPayment",
    [
        "merchantId",
        "merchantSiteId",
        "clientRequestId",
        "amount",
        "currency",
        "timeStamp",
        "secretKey",
    ],
    urls=ALL_URLS,
)


class PaymentService(Service[ResultT]):
    """Payment operations."""

    def payment(self, **kwargs: Any) -> ResultT:
        """Process a payment request (``/payment``).

        Supports ``transactionType`` values: ``"Sale"``, ``"Auth"``, ``"PreAuth"``.

        Required kwargs:
            sessionToken, amount, currency, paymentOption
        Optional:
            userTokenId, clientUniqueId, isRebilling, deviceDetails,
            billingAddress, shippingAddress, userDetails, merchantDetails,
            urlDetails, dynamicDescriptor, addendums, currencyConversion,
            isPartialApproval, recipientDetails, items, subMerchant, mcc, etc.

        With ``isPartialApproval="1"`` an approved payment can be for less than you asked:
        compare ``processedAmount`` in ``partialApproval`` before you ship.
        """
        return self._send(PAYMENT, kwargs)

    def payment_cc(self, **kwargs: Any) -> ResultT:
        """Process a credit-card payment (``/paymentCC``, legacy endpoint)."""
        return self._send(PAYMENT_CC, kwargs)

    def payment_apm(self, **kwargs: Any) -> ResultT:
        """Process an Alternative Payment Method payment (``/paymentAPM``).

        Additional required kwargs:
            paymentMethod
        """
        return self._send(PAYMENT_APM, kwargs)

    def init_payment(self, **kwargs: Any) -> ResultT:
        """Initialize a payment — determines 3DS support (``/initPayment``).

        This call must precede ``/payment`` when 3D Secure is required.

        Required kwargs:
            sessionToken, amount, currency, paymentOption
        """
        return self._send(INIT_PAYMENT, kwargs)

    def get_payment_status(self, session_token: str) -> ResultT:
        """Retrieve the status of the most recent payment for a session (``/getPaymentStatus``).

        Args:
            session_token: The session token from ``openOrder`` or ``getSessionToken``.
        """
        return self._send(GET_PAYMENT_STATUS, {"sessionToken": session_token})

    def get_transaction_details(self, **kwargs: Any) -> ResultT:
        """Look up a card transaction (``/getTransactionDetails``).

        Use it to find out what happened after ``UnknownOutcomeError``. The status is
        in ``transactionDetails.transactionStatus``; ``is_approved`` reads it. If several
        transactions share a ``clientUniqueId``, Nuvei returns only the latest.

        Required kwargs (one of):
            transactionId, clientUniqueId
        """
        return self._send(GET_TRANSACTION_DETAILS, kwargs)

    def p2p_payment(self, **kwargs: Any) -> ResultT:
        """Send money from one person to another (``/p2pPayment``).

        The overall result is in ``operationStatus``; ``is_approved`` reads it.

        Required kwargs:
            sessionToken, amount, currency, senderDetails, recipientDetails
        """
        return self._send(P2P_PAYMENT, kwargs)

    def account_capture(self, **kwargs: Any) -> ResultT:
        """Capture APM account details for future use (``/accountCapture``).

        Required kwargs:
            sessionToken, userTokenId, paymentMethod, currencyCode,
            countryCode, amount
        """
        return self._send(ACCOUNT_CAPTURE, kwargs)

    def get_mcp_rates(self, **kwargs: Any) -> ResultT:
        """Retrieve Multi-Currency Pricing (MCP) exchange rates (``/getMcpRates``).

        Required kwargs:
            sessionToken, fromCurrency
        Optional:
            toCurrency (list), paymentMethods (list), rateType (``"payout"`` for payout rates)
        """
        return self._send(GET_MCP_RATES, kwargs)

    def get_dcc_details(self, **kwargs: Any) -> ResultT:
        """Retrieve Dynamic Currency Conversion details (``/getDccDetails``).

        Required kwargs:
            sessionToken, clientUniqueId, originalAmount, originalCurrency, currency
        Optional:
            cardNumber
        """
        return self._send(GET_DCC_DETAILS, kwargs)


AsyncPaymentService = PaymentService
