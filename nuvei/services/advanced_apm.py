"""Advanced APM Integration service.

Endpoints: ``/addBankAccount``, ``/enrollAccount``, ``/fundAccount``,
``/getAccountDetails``, ``/getDocumentUrl``.

These endpoints provide advanced APM operations for bank account management,
enrollment, and funding.
"""

from __future__ import annotations

from typing import Any

from .._endpoint import NOTIFICATION_URL, Endpoint, ResultT, Service

ADD_BANK_ACCOUNT = Endpoint("addBankAccount")
ENROLL_ACCOUNT = Endpoint("enrollAccount", urls=NOTIFICATION_URL)
FUND_ACCOUNT = Endpoint("fundAccount", urls=NOTIFICATION_URL)
GET_ACCOUNT_DETAILS = Endpoint("getAccountDetails", read_only=True)
GET_DOCUMENT_URL = Endpoint("getDocumentUrl")


class AdvancedAPMService(Service[ResultT]):
    """Advanced APM integration operations."""

    def add_bank_account(self, **kwargs: Any) -> ResultT:
        """Add a bank account for an APM (``/addBankAccount``).

        Required kwargs:
            sessionToken, paymentOption.alternativePaymentMethod.paymentMethod,
            userId, bankAccount.accountNumber, bankAccount.routingNumber,
            userTokenId
        """
        return self._send(ADD_BANK_ACCOUNT, kwargs)

    def enroll_account(self, **kwargs: Any) -> ResultT:
        """Enroll a user account for an APM (``/enrollAccount``).

        Required kwargs:
            sessionToken, clientUniqueId,
            paymentOption.alternativePaymentMethod.paymentMethod,
            userId, userTokenId
        """
        return self._send(ENROLL_ACCOUNT, kwargs)

    def fund_account(self, **kwargs: Any) -> ResultT:
        """Fund a user account via APM (``/fundAccount``).

        Required kwargs:
            sessionToken, clientUniqueId,
            paymentOption.alternativePaymentMethod.paymentMethod,
            userId
        """
        return self._send(FUND_ACCOUNT, kwargs)

    def get_account_details(self, **kwargs: Any) -> ResultT:
        """Retrieve APM account details (``/getAccountDetails``).

        Required kwargs:
            sessionToken, clientUniqueId,
            paymentOption.alternativePaymentMethod.paymentMethod,
            userId
        """
        return self._send(GET_ACCOUNT_DETAILS, kwargs)

    def get_document_url(self, **kwargs: Any) -> ResultT:
        """Retrieve the URL for a specific APM document (``/getDocumentUrl``).

        Required kwargs:
            sessionToken, clientUniqueId,
            paymentOption.alternativePaymentMethod.paymentMethod,
            documentType
        """
        return self._send(GET_DOCUMENT_URL, kwargs)


AsyncAdvancedAPMService = AdvancedAPMService
