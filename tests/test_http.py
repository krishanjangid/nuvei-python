"""Tests that go through httpx for both clients, with only the network replaced."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

import pytest

from nuvei import (
    APIError,
    AsyncNuvei,
    AuthenticationError,
    ConfigurationError,
    InvalidResponseError,
    Nuvei,
    NuveiError,
    TransportError,
    ValidationError,
)

SECRET = "k-secret"
OK = {"status": "SUCCESS", "errCode": 0, "sessionToken": "tok"}

# Orders extracted from Nuvei's API reference, not from the SDK.
DOCUMENTED = json.loads((Path(__file__).parent / "data" / "documented_checksums.json").read_text())

# Sent with a checksum although the reference lists none for them.
SIGNED_BUT_UNDOCUMENTED = {
    "initPayment",
    "paymentCC",
    "paymentAPM",
    "dynamic3D",
    "getOrderDetails",
    "getSubscriptionPlans",
}

MONEY = {"amount": "10.00", "currency": "USD"}
RELATED = {**MONEY, "clientUniqueId": "cu", "relatedTransactionId": "t1", "authCode": "a1", "comment": "c"}
USER = {"userTokenId": "u1", "firstName": "Jo", "lastName": "Do", "countryCode": "US", "email": "jo@example.com"}
UPO = {"userTokenId": "u1", "userPaymentOptionId": "77"}
EXPIRY = {"ccExpMonth": "12", "ccExpYear": "2030", "ccNameOnCard": "Jo Do"}

ENDPOINTS: list[tuple[str, str, dict[str, Any], str]] = [
    ("authentication", "get_session_token", {}, "getSessionToken"),
    ("orders", "open_order", MONEY, "openOrder"),
    ("orders", "update_order", MONEY, "updateOrder"),
    ("orders", "get_order_details", {"orderId": "1"}, "getOrderDetails"),
    ("payments", "payment", MONEY, "payment"),
    ("payments", "payment_cc", MONEY, "paymentCC"),
    ("payments", "payment_apm", MONEY, "paymentAPM"),
    ("payments", "init_payment", MONEY, "initPayment"),
    ("payments", "get_payment_status", {"session_token": "tok"}, "getPaymentStatus"),
    ("payments", "get_transaction_details", {"transactionId": "t1", "clientUniqueId": "cu"}, "getTransactionDetails"),
    ("payments", "p2p_payment", MONEY, "p2pPayment"),
    ("payments", "account_capture", {"sessionToken": "tok"}, "accountCapture"),
    ("payments", "get_mcp_rates", {"sessionToken": "tok"}, "getMcpRates"),
    ("payments", "get_dcc_details", {"sessionToken": "tok"}, "getDccDetails"),
    ("financial", "settle_transaction", RELATED, "settleTransaction"),
    ("financial", "refund_transaction", RELATED, "refundTransaction"),
    ("financial", "void_transaction", RELATED, "voidTransaction"),
    ("financial", "payout", {**MONEY, "userTokenId": "u1"}, "payout"),
    ("financial", "get_payout_status", {"clientRequestId": "r1"}, "getPayoutStatus"),
    ("three_d_secure", "authorize3d", MONEY, "authorize3d"),
    ("three_d_secure", "verify3d", MONEY, "verify3d"),
    ("three_d_secure", "dynamic3d", MONEY, "dynamic3D"),
    ("card_operations", "card_tokenization", {"sessionToken": "tok"}, "cardTokenization"),
    ("card_operations", "get_card_details", {"sessionToken": "tok"}, "getCardDetails"),
    ("users", "create_user", USER, "createUser"),
    ("users", "update_user", USER, "updateUser"),
    ("users", "get_user_details", {"userTokenId": "u1"}, "getUserDetails"),
    (
        "user_payment_options",
        "add_upo_credit_card",
        {**EXPIRY, "userTokenId": "u1", "ccCardNumber": "4111"},
        "addUPOCreditCard",
    ),
    (
        "user_payment_options",
        "add_upo_credit_card_by_temp_token",
        {"userTokenId": "u1", "ccTempToken": "tt"},
        "addUPOCreditCardByTempToken",
    ),
    (
        "user_payment_options",
        "add_upo_credit_card_by_token",
        {
            **EXPIRY,
            "userTokenId": "u1",
            "ccToken": "ct",
            "brand": "VISA",
            "uniqueCC": "q",
            "bin": "411111",
            "last4Digits": "1111",
        },
        "addUPOCreditCardByToken",
    ),
    ("user_payment_options", "add_upo_apm", {"userTokenId": "u1", "paymentMethodName": "apmgw_X"}, "addUPOAPM"),
    ("user_payment_options", "edit_upo_cc", {**UPO, **EXPIRY}, "editUPOCC"),
    ("user_payment_options", "edit_upo_apm", UPO, "editUPOAPM"),
    ("user_payment_options", "get_user_upos", {"userTokenId": "u1"}, "getUserUPOs"),
    ("user_payment_options", "delete_upo", UPO, "deleteUPO"),
    ("user_payment_options", "suspend_upo", UPO, "suspendUPO"),
    ("user_payment_options", "enable_upo", UPO, "enableUPO"),
    ("user_payment_options", "get_merchant_payment_methods", {}, "getMerchantPaymentMethods"),
    (
        "subscriptions",
        "create_plan",
        {"name": "P", "initialAmount": "1.00", "recurringAmount": "2.00", "currency": "USD"},
        "createPlan",
    ),
    (
        "subscriptions",
        "edit_plan",
        {"planId": "9", "initialAmount": "1.00", "recurringAmount": "2.00", "currency": "USD"},
        "editPlan",
    ),
    ("subscriptions", "get_plans_list", {"currency": "USD", "planStatus": "ACTIVE"}, "getPlansList"),
    (
        "subscriptions",
        "create_subscription",
        {**UPO, "planId": "9", "initialAmount": "1.00", "recurringAmount": "2.00", "currency": "USD"},
        "createSubscription",
    ),
    (
        "subscriptions",
        "edit_subscription",
        {"subscriptionId": "5", "userPaymentOptionId": "77", "recurringAmount": "2.00", "currency": "USD"},
        "editSubscription",
    ),
    ("subscriptions", "cancel_subscription", {"subscriptionId": "5"}, "cancelSubscription"),
    ("subscriptions", "get_subscriptions_list", {"userTokenId": "u1"}, "getSubscriptionsList"),
    ("subscriptions", "get_subscription_plans", {}, "getSubscriptionPlans"),
    ("advanced_apm", "add_bank_account", {"sessionToken": "tok"}, "addBankAccount"),
    ("advanced_apm", "enroll_account", {"sessionToken": "tok"}, "enrollAccount"),
    ("advanced_apm", "fund_account", {"sessionToken": "tok"}, "fundAccount"),
    ("advanced_apm", "get_account_details", {"sessionToken": "tok"}, "getAccountDetails"),
    ("advanced_apm", "get_document_url", {"sessionToken": "tok"}, "getDocumentUrl"),
    (
        "google_pay",
        "register_domains",
        {"domainNames": ["a.example.com"], "agreedToGooglePayTermsAndConditions": "true"},
        "registerGooglePayDomains",
    ),
    ("google_pay", "unregister_domains", {"domainNames": ["a.example.com"]}, "unregisterGooglePayDomains"),
    ("google_pay", "get_registered_domains", {}, "getRegisteredGooglePayDomains"),
    ("paze", "get_client_info", {"session_token": "tok"}, "getClientInfo"),
    (
        "disputes",
        "pre_dispute_decision",
        {"alertDetails": {"correlationId": "c1"}, "decisionDetails": {"decisionDescription": "previously_refunded"}},
        "preDisputeDecision",
    ),
]


@pytest.mark.parametrize(("service", "method", "params", "endpoint"), ENDPOINTS, ids=[e[1] for e in ENDPOINTS])
async def test_request_contract(call, http, service, method, params, endpoint):
    route = http.post(f"{endpoint}.do").respond(json=OK)

    assert await call(service, method, **params) == OK

    sent = json.loads(route.calls.last.request.content)
    documented = DOCUMENTED.get(endpoint)
    if documented is None:
        assert ("checksum" in sent) == (endpoint in SIGNED_BUT_UNDOCUMENTED)
        return
    values = {**sent, **sent.get("decisionDetails", {}), "merchantSecretKey": SECRET}
    text = "".join("".join(values.get(field, "")) for field in documented["fields"])
    assert sent["checksum"] == hashlib.sha256(text.encode()).hexdigest()
    assert (sent["merchantId"], sent["merchantSiteId"]) == ("mid", "sid")


@pytest.mark.parametrize("client_class", [Nuvei, AsyncNuvei])
def test_every_service_method_has_a_contract_case(client_class):
    client = client_class("mid", "sid", SECRET, "test")
    services = {name: value for name, value in vars(client).items() if type(value).__module__.startswith("nuvei.serv")}
    del services["withdrawals"]  # tests/test_services_withdrawals.py
    methods = {(name, m) for name, value in services.items() for m in dir(value) if not m.startswith("_")}
    assert methods == {(service, method) for service, method, _, _ in ENDPOINTS} | {("google_pay", "get_merchant_info")}


async def test_google_pay_merchant_info_is_a_get(call, http):
    """The sandbox answers HTTP 405 to a POST."""
    body = {"status": "SUCCESS", "merchantInfo": {"merchantOrigin": "a.example.com", "authJwt": "jwt"}}
    route = http.get("googlePayMerchantInfoJwt.do").respond(json=body)

    assert await call("google_pay", "get_merchant_info", merchantOrigin="a.example.com", sessionToken="tok") == body

    request = route.calls.last.request
    assert dict(request.url.params) == {"merchantOrigin": "a.example.com", "sessionToken": "tok"}
    assert request.content == b""


async def test_google_pay_domain_not_registered(call, http):
    body = {"status": "ERROR", "errCode": "9152", "reason": "Domain is not enabled"}
    http.get("googlePayMerchantInfoJwt.do").respond(json=body)

    with pytest.raises(APIError, match="Domain is not enabled") as caught:
        await call("google_pay", "get_merchant_info", merchantOrigin="b.example.com", sessionToken="tok")

    assert caught.value.err_code == 9152


@pytest.mark.parametrize(
    ("status", "content"),
    [
        (502, b"<html>Bad Gateway</html>"),
        (503, b"upstream"),
        (500, b"[1, 2]"),
        (200, b"<html>maintenance</html>"),
        (200, b"[1, 2]"),
        (200, b'"text"'),
        (200, b""),
        (200, b"\xff\xfe\x00"),
        (302, b"<html>moved</html>"),
        (200, b'{"errCode": 0, "transactionStatus": "APPROVED"}'),
        (200, b'{"status": null, "transactionId": "1"}'),
        (200, b'{"status": ""}'),
        (200, b'{"status": 0}'),
        (200, b"{}"),
    ],
)
async def test_unusable_body_raises_invalid_response(call, http, status, content):
    http.post("payment.do").respond(status, content=content)

    with pytest.raises(InvalidResponseError) as caught:
        await call("payments", "payment", **MONEY)

    assert isinstance(caught.value, TransportError)
    assert caught.value.http_status == status


async def test_body_excerpt_is_truncated_and_not_in_the_message(call, http):
    http.post("payment.do").respond(502, text="card 4111111111111111 " + "x" * 5000)

    with pytest.raises(InvalidResponseError) as caught:
        await call("payments", "payment", **MONEY)

    assert len(caught.value.body_excerpt) == 500
    assert "4111111111111111" not in str(caught.value)


@pytest.mark.parametrize(
    ("service", "method", "endpoint", "error"),
    [
        ("payments", "payment", "payment", APIError),
        ("authentication", "get_session_token", "getSessionToken", AuthenticationError),
    ],
)
async def test_nuvei_error_status_raises(call, http, service, method, endpoint, error):
    http.post(f"{endpoint}.do").respond(json={"status": "ERROR", "errCode": 1001, "reason": "Invalid checksum"})

    with pytest.raises(error, match="Invalid checksum") as caught:
        await call(service, method)

    assert caught.value.err_code == 1001


async def test_declined_payment_is_returned(call, http):
    body = {"status": "SUCCESS", "errCode": 0, "transactionStatus": "DECLINED"}
    http.post("payment.do").respond(json=body)

    assert await call("payments", "payment", **MONEY) == body


CIRCULAR: list[Any] = []
CIRCULAR.append(CIRCULAR)


@pytest.mark.parametrize("value", [object(), CIRCULAR], ids=["type-error", "value-error"])
async def test_data_that_is_not_json_raises_validation_error(call, http, value):
    with pytest.raises(ValidationError):
        await call("users", "get_user_details", userTokenId="u1", extra=value)


@pytest.mark.parametrize("environment", ["sandbox", "", None])
def test_unknown_environment(environment):
    with pytest.raises(ConfigurationError, match="Unknown environment") as caught:
        Nuvei("mid", "sid", SECRET, environment)

    assert isinstance(caught.value, NuveiError)
    assert isinstance(caught.value, ValueError)
