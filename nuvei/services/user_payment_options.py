"""User Payment Option (UPO) management.

Endpoints: ``/addUPOCreditCard``, ``/addUPOCreditCardByTempToken``,
``/addUPOCreditCardByToken``, ``/getUserUPOs``, ``/editUPOCC``,
``/editUPOAPM``, ``/deleteUPO``, ``/suspendUPO``, ``/enableUPO``,
``/addUPOAPM``, ``/getMerchantPaymentMethods``.
"""

from __future__ import annotations

from typing import Any

from .._endpoint import Endpoint, ResultT, Service

UPO_SIMPLE_CHECKSUM_FIELDS = [
    "merchantId",
    "merchantSiteId",
    "userTokenId",
    "clientRequestId",
    "userPaymentOptionId",
    "timeStamp",
    "secretKey",
]

UPO_SESSION_CHECKSUM_FIELDS = [
    "merchantId",
    "merchantSiteId",
    "clientRequestId",
    "timeStamp",
    "secretKey",
]

GET_UPOS_CHECKSUM_FIELDS = [
    "merchantId",
    "merchantSiteId",
    "userTokenId",
    "clientRequestId",
    "timeStamp",
    "secretKey",
]

ADD_CREDIT_CARD_CHECKSUM_FIELDS = [
    "merchantId",
    "merchantSiteId",
    "userTokenId",
    "clientRequestId",
    "ccCardNumber",
    "ccExpMonth",
    "ccExpYear",
    "ccNameOnCard",
    "billingAddress",
    "timeStamp",
    "secretKey",
]

ADD_CREDIT_CARD_BY_TOKEN_CHECKSUM_FIELDS = [
    "merchantId",
    "merchantSiteId",
    "userTokenId",
    "clientRequestId",
    "ccExpMonth",
    "ccExpYear",
    "ccNameOnCard",
    "ccToken",
    "brand",
    "uniqueCC",
    "bin",
    "last4Digits",
    "billingAddress",
    "timeStamp",
    "secretKey",
]

ADD_UPO_APM_CHECKSUM_FIELDS = [
    "merchantId",
    "merchantSiteId",
    "userTokenId",
    "clientRequestId",
    "paymentMethodName",
    "apmData",
    "billingAddress",
    "timeStamp",
    "secretKey",
]

EDIT_UPO_CC_CHECKSUM_FIELDS = [
    "merchantId",
    "merchantSiteId",
    "userTokenId",
    "clientRequestId",
    "userPaymentOptionId",
    "ccExpMonth",
    "ccExpYear",
    "ccNameOnCard",
    "billingAddress",
    "timeStamp",
    "secretKey",
]

EDIT_UPO_APM_CHECKSUM_FIELDS = [
    "merchantId",
    "merchantSiteId",
    "userTokenId",
    "clientRequestId",
    "userPaymentOptionId",
    "apmData",
    "billingAddress",
    "timeStamp",
    "secretKey",
]

MERCHANT_PM_CHECKSUM_FIELDS = [
    "merchantId",
    "merchantSiteId",
    "clientRequestId",
    "timeStamp",
    "secretKey",
]

ADD_UPO_CREDIT_CARD = Endpoint("addUPOCreditCard", ADD_CREDIT_CARD_CHECKSUM_FIELDS)
ADD_UPO_CREDIT_CARD_BY_TEMP_TOKEN = Endpoint("addUPOCreditCardByTempToken", UPO_SESSION_CHECKSUM_FIELDS)
ADD_UPO_CREDIT_CARD_BY_TOKEN = Endpoint("addUPOCreditCardByToken", ADD_CREDIT_CARD_BY_TOKEN_CHECKSUM_FIELDS)
ADD_UPO_APM = Endpoint("addUPOAPM", ADD_UPO_APM_CHECKSUM_FIELDS)
EDIT_UPO_CC = Endpoint("editUPOCC", EDIT_UPO_CC_CHECKSUM_FIELDS)
EDIT_UPO_APM = Endpoint("editUPOAPM", EDIT_UPO_APM_CHECKSUM_FIELDS)
GET_USER_UPOS = Endpoint("getUserUPOs", GET_UPOS_CHECKSUM_FIELDS, read_only=True)
DELETE_UPO = Endpoint("deleteUPO", UPO_SIMPLE_CHECKSUM_FIELDS)
SUSPEND_UPO = Endpoint("suspendUPO", UPO_SIMPLE_CHECKSUM_FIELDS)
ENABLE_UPO = Endpoint("enableUPO", UPO_SIMPLE_CHECKSUM_FIELDS)
GET_MERCHANT_PAYMENT_METHODS = Endpoint("getMerchantPaymentMethods", MERCHANT_PM_CHECKSUM_FIELDS, read_only=True)


class UserPaymentOptionService(Service[ResultT]):
    """UPO management."""

    def add_upo_credit_card(self, **kwargs: Any) -> ResultT:
        """Add a credit card as a User Payment Option (``/addUPOCreditCard``).

        Required kwargs:
            userTokenId, ccCardNumber, ccExpMonth, ccExpYear, ccNameOnCard
        Optional:
            billingAddress (object), userPaymentOptionId
        """
        return self._send(ADD_UPO_CREDIT_CARD, kwargs)

    def add_upo_credit_card_by_temp_token(self, **kwargs: Any) -> ResultT:
        """Add a credit card UPO using a temporary token (``/addUPOCreditCardByTempToken``).

        Required kwargs:
            sessionToken, userTokenId, ccTempToken
        """
        return self._send(ADD_UPO_CREDIT_CARD_BY_TEMP_TOKEN, kwargs)

    def add_upo_credit_card_by_token(self, **kwargs: Any) -> ResultT:
        """Add a credit card UPO by permanent token (``/addUPOCreditCardByToken``).

        Required kwargs:
            userTokenId, ccExpMonth, ccExpYear, ccNameOnCard, ccToken,
            brand, uniqueCC, bin, last4Digits
        Optional:
            billingAddress
        """
        return self._send(ADD_UPO_CREDIT_CARD_BY_TOKEN, kwargs)

    def add_upo_apm(self, **kwargs: Any) -> ResultT:
        """Add an Alternative Payment Method as a UPO (``/addUPOAPM``).

        Required kwargs:
            userTokenId, paymentMethodName, apmData (object)
        Optional:
            billingAddress
        """
        return self._send(ADD_UPO_APM, kwargs)

    def edit_upo_cc(self, **kwargs: Any) -> ResultT:
        """Edit an existing credit card UPO (``/editUPOCC``).

        Required kwargs:
            userTokenId, userPaymentOptionId, ccExpMonth, ccExpYear, ccNameOnCard
        Optional:
            billingAddress
        """
        return self._send(EDIT_UPO_CC, kwargs)

    def edit_upo_apm(self, **kwargs: Any) -> ResultT:
        """Edit an existing APM UPO (``/editUPOAPM``).

        Required kwargs:
            userTokenId, userPaymentOptionId, apmData (object)
        Optional:
            billingAddress
        """
        return self._send(EDIT_UPO_APM, kwargs)

    def get_user_upos(self, **kwargs: Any) -> ResultT:
        """Retrieve all UPOs for a user (``/getUserUPOs``).

        Required kwargs:
            userTokenId
        """
        return self._send(GET_USER_UPOS, kwargs)

    def delete_upo(self, **kwargs: Any) -> ResultT:
        """Permanently delete a UPO (``/deleteUPO``).

        Required kwargs:
            userTokenId, userPaymentOptionId
        """
        return self._send(DELETE_UPO, kwargs)

    def suspend_upo(self, **kwargs: Any) -> ResultT:
        """Temporarily suspend a UPO (``/suspendUPO``).

        Required kwargs:
            userTokenId, userPaymentOptionId
        """
        return self._send(SUSPEND_UPO, kwargs)

    def enable_upo(self, **kwargs: Any) -> ResultT:
        """Re-enable a previously suspended UPO (``/enableUPO``).

        Required kwargs:
            userTokenId, userPaymentOptionId
        """
        return self._send(ENABLE_UPO, kwargs)

    def get_merchant_payment_methods(self, **kwargs: Any) -> ResultT:
        """List all payment methods available for the merchant (``/getMerchantPaymentMethods``).

        Optional kwargs:
            sessionToken, currencyCode, countryCode, languageCode
        """
        return self._send(GET_MERCHANT_PAYMENT_METHODS, kwargs)


AsyncUserPaymentOptionService = UserPaymentOptionService
