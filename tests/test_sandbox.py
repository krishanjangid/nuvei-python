"""Live checks against Nuvei's sandbox. They run only if NUVEI_SANDBOX_TESTS=1 and the keys below are set.

NUVEI_MERCHANT_ID, NUVEI_MERCHANT_SITE_ID, NUVEI_SECRET_KEY, NUVEI_HASH_ALGORITHM (optional)
"""

from __future__ import annotations

import os
import uuid

import pytest

from nuvei import APIError, AuthenticationError, Nuvei, is_approved

from .test_services_withdrawals import METHODS

pytestmark = pytest.mark.skipif(os.environ.get("NUVEI_SANDBOX_TESTS") != "1", reason="needs Nuvei sandbox keys")

URLS = {
    "backUrl": "https://example.com/back",
    "notificationUrl": "https://example.com/dmn",
    "pendingUrl": "https://example.com/pending",
    "failureUrl": "https://example.com/failure",
    "successUrl": "https://example.com/success",
}
ADDRESS = {
    "firstName": "Jane", "lastName": "Smith", "address": "1 Main St", "phone": "5551234567", "zip": "78701",
    "city": "Austin", "countryCode": "US", "state": "TX", "email": "jane.smith@example.com", "county": "Travis",
}


def unique() -> str:
    return f"sdk-{uuid.uuid4().hex[:20]}"


@pytest.fixture(scope="module")
def nuvei():
    keys = (os.environ[f"NUVEI_{name}"] for name in ("MERCHANT_ID", "MERCHANT_SITE_ID", "SECRET_KEY"))
    with Nuvei(*keys, "test", algorithm=os.environ.get("NUVEI_HASH_ALGORITHM", "sha256"), url_details=URLS) as client:
        yield client


@pytest.fixture
def user(nuvei):
    token = unique()
    nuvei.users.create_user(userTokenId=token, countryCode="US", email="jane.smith@example.com")
    return token


def pay(nuvei, transaction_type, card="4761344136141390"):
    return nuvei.payments.payment(
        sessionToken=nuvei.authentication.get_session_token()["sessionToken"],
        transactionType=transaction_type, amount="10.00", currency="USD", clientUniqueId=unique(),
        paymentOption={"card": {
            "cardNumber": card, "cardHolderName": "Jane Smith",
            "expirationMonth": "12", "expirationYear": "2030", "CVV": "217",
        }},
        billingAddress={"country": "US", "email": "jane.smith@example.com"},
        deviceDetails={"ipAddress": "93.146.254.172"},
    )


def related(payment, amount):
    return {
        "relatedTransactionId": payment["transactionId"], "authCode": payment["authCode"], "amount": amount,
        "currency": "USD", "clientUniqueId": unique(), "comment": "sdk check",
    }


def test_settle_and_refund(nuvei):
    settled = nuvei.financial.settle_transaction(
        **related(pay(nuvei, "Auth"), "10.00"), descriptorMerchantName="SDK", descriptorMerchantPhone="5551234567",
    )
    assert is_approved(settled)
    assert is_approved(nuvei.financial.refund_transaction(**related(pay(nuvei, "Sale"), "4.00")))


def test_void(nuvei):
    assert is_approved(nuvei.financial.void_transaction(**related(pay(nuvei, "Auth"), "10.00")))


def test_decline(nuvei):
    assert pay(nuvei, "Sale", "4008370896662369")["transactionStatus"] == "DECLINED"


def test_saved_card(nuvei, user):
    card = {"userTokenId": user, "ccExpMonth": "12", "ccExpYear": "2030", "ccNameOnCard": "Jane Smith"}
    options = nuvei.user_payment_options
    added = options.add_upo_credit_card(**card, ccCardNumber="4761344136141390", billingAddress=ADDRESS)
    option = str(added["userPaymentOptionId"])
    options.edit_upo_cc(**card, userPaymentOptionId=option, billingAddress=ADDRESS)
    options.delete_upo(userTokenId=user, userPaymentOptionId=option)


def test_list_filters(nuvei, user):
    nuvei.subscriptions.get_plans_list(planIds=["1", "2"], currency="USD", planStatus="ACTIVE")
    nuvei.subscriptions.get_subscriptions_list(
        userTokenId=user, planIds=["1", "2"], subscriptionIds=["3", "4"], subscriptionStatuses=["ACTIVE", "INACTIVE"],
    )


def test_order_details(nuvei):
    order = nuvei.orders.open_order(amount="10.00", currency="USD", clientUniqueId=unique())
    nuvei.orders.get_order_details(sessionToken=order["sessionToken"], orderId=order["orderId"])


def test_google_pay_merchant_info(nuvei):
    domains = nuvei.google_pay.get_registered_domains().get("domains")
    if not domains:
        pytest.skip("no Google Pay domain is registered for these keys")
    token = nuvei.authentication.get_session_token()["sessionToken"]
    info = nuvei.google_pay.get_merchant_info(merchantOrigin=domains[0], sessionToken=token)["merchantInfo"]
    assert info["authJwt"] and info["merchantOrigin"] == domains[0]


@pytest.mark.parametrize("method", METHODS)
def test_withdrawal_signature(nuvei, method):
    """Names a customer, request or order that cannot exist, so nothing is created or changed."""
    fields = dict(METHODS[method][2])
    for name, value in (("userTokenId", unique()), ("merchantSiteIds", [nuvei.merchant_site_id])):
        if name in fields:
            fields[name] = value
    try:
        getattr(nuvei.withdrawals, method)(**fields)
    except AuthenticationError:
        raise
    except APIError as exc:
        assert "not found" in exc.reason or "Invalid userTokenId" in exc.reason
