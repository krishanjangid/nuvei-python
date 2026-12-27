"""The withdrawal API. The signing orders below were found in Nuvei's sandbox, one field at a time."""

from __future__ import annotations

import hashlib
import json
from typing import Any

import httpx
import pytest
import respx

from nuvei import APIError, AsyncNuvei, AuthenticationError, Nuvei, TransportError

DATES = {"fromDate": "202612010000", "toDate": "202612272359"}
AMOUNTS = {"fromAmount": "1", "toAmount": "1000", "currency": "USD"}
COUNTS = {"from": "2", "to": "5"}
USER = {
    "firstName": "Jane",
    "lastName": "Smith",
    "address": "1 Main St",
    "phone": "555",
    "zip": "78701",
    "city": "Austin",
    "countryCode": "US",
    "state": "TX",
    "email": "jane@example.com",
}
DEVICE = {
    "deviceType": "DESKTOP",
    "deviceName": "name",
    "deviceOS": "os",
    "browser": "chrome",
    "ipAddress": "203.0.113.10",
}
REQUEST = {"wdRequestId": "-1", "merchantWDRequestId": "r-1"}
ANSWER = {**REQUEST, "userAccountId": "a-1", "operatorName": "op", "comment": "why"}
ORDER = {
    "wdOrderId": "-1",
    "merchantWDOrderId": "o-1",
    "userAccountId": "a-1",
    "triggerAutoSeal": "false",
    "operatorName": "op",
    "comment": "why",
}
ORDER_FILTERS: dict[str, Any] = {
    "userTokenId": "u-1",
    "userId": "id-1",
    "wdOrderId": "-1",
    "wdRequestId": "-2",
    "gwTrxId": "-3",
    "apmTrxId": "-4",
    "merchantWDOrderId": "o-1",
    "merchantUniqueId": "m-1",
    "dateRange": DATES,
    "statusList": ["Settled", "Pending"],
    "requestDateRange": DATES,
    "requestAmountRange": AMOUNTS,
    "orderAmountRange": AMOUNTS,
    "userRegistrationDateRange": DATES,
    "requestStatusList": ["Approved"],
    "requestPaymentMethod": "cc_card",
    "numOfPMsRange": COUNTS,
    "netDepositRange": COUNTS,
    "countryIsoList": ["GB", "US"],
    "sortField": "requestedAmount",
    "sortOrder": "ASC",
    "paymentMethodsList": ["cc_card"],
    "firstResult": "0",
    "maxResults": "7",
    "operatorName": "op",
    "wdRequestOrderCountRange": COUNTS,
    "merchantSiteIds": ["sid"],
    "executionTimeRange": DATES,
}
NET_DEPOSIT = {"userTokenId": "u-1", "currency": "USD", "userPMId": "-1"}

# method: (endpoint, whether it only reads, every field in signing order)
METHODS: dict[str, tuple[str, bool, dict[str, Any]]] = {
    "submit_request": (
        "submitRequest",
        False,
        {
            "userTokenId": "u-1",
            "userId": "id-1",
            "userPMId": "-1",
            "userDetails": USER,
            "amount": "10.55",
            "currency": "USD",
            "merchantWDRequestId": "r-1",
            "merchantUniqueId": "m-1",
            "userAccountId": "a-1",
            "customSiteName": "site",
            **{f"customField{n}": f"c{n}" for n in range(1, 16)},
            "successUrl": "https://a.example/ok",
            "failUrl": "https://a.example/no",
            "deviceDetails": DEVICE,
        },
    ),
    "approve_request": (
        "approveRequest",
        False,
        {
            **ANSWER,
            "successUrl": "https://a.example/ok",
            "failUrl": "https://a.example/no",
        },
    ),
    "cancel_request": ("cancelRequest", False, {"userTokenId": "u-1", **REQUEST, "userAccountId": "a-1"}),
    "decline_request": ("declineRequest", False, ANSWER),
    "seal_request": ("sealRequest", False, ANSWER),
    "get_requests": (
        "getRequests",
        True,
        {
            "wdRequestOrderCount": "3",
            "userTokenId": "u-1",
            "userId": "id-1",
            **REQUEST,
            "merchantUniqueId": "m-1",
            "dateRange": DATES,
            "statusList": ["Approved"],
            "stateList": ["OPEN"],
            "paymentMethodsList": ["cc_card"],
            "countryIsoList": ["GB"],
            "amountRange": AMOUNTS,
            "userRegistrationDateRange": DATES,
            "sortField": "requestedAmount",
            "sortOrder": "ASC",
            "firstResult": "0",
            "maxResults": "7",
            "operatorName": "op",
            "wdRequestOrderCountRange": COUNTS,
            "merchantSiteIds": ["sid"],
        },
    ),
    "get_candidates_for_refund": ("getCandidatesForRefund", True, {"wdRequestId": "-1"}),
    "place_order": (
        "placeWithdrawalOrder",
        False,
        {
            **REQUEST,
            "merchantWDOrderId": "o-1",
            "merchantUniqueId": "m-1",
            "userPMId": "-1",
            "amount": "10.55",
            "currency": "USD",
            "settlementType": "0",
            "gwRelatedTransactionId": "-5",
            "userAccountId": "a-1",
            "operatorName": "op",
            "comment": "why",
            "successUrl": "https://a.example/ok",
            "failUrl": "https://a.example/no",
        },
    ),
    "settle_order": ("settleWithdrawalOrder", False, ORDER),
    "settle_orders": (
        "settleOrdersInBatch",
        False,
        {
            "wdOrderIds": ["-1", "-2"],
            "operatorName": "op",
            "comment": "why",
        },
    ),
    "delete_order": ("deleteWithdrawalOrder", False, ORDER),
    "update_orders": (
        "updateOrdersDetails",
        False,
        {
            "wdOrderIds": ["-1"],
            "operatorName": "op",
            "details": {"executionTime": "202701011200"},
        },
    ),
    "get_orders": ("getOrders", True, ORDER_FILTERS),
    "get_order_ids": ("getOrderIds", True, ORDER_FILTERS),
    "get_net_deposits": ("getNetDeposits", True, NET_DEPOSIT),
    "get_payment_method_net_deposits": ("getUserPaymentMethodNetDeposits", True, NET_DEPOSIT),
    "update_net_deposit": (
        "updateNetDepositValue",
        False,
        {
            "userTokenId": "u-1",
            "userPMId": "-1",
            "amount": "10.55",
            "movementType": "2",
            "currency": "USD",
        },
    ),
}


def backwards(value: Any) -> Any:
    return {k: backwards(v) for k, v in reversed(list(value.items()))} if isinstance(value, dict) else value


def joined(value: Any) -> str:
    items = value.values() if isinstance(value, dict) else value
    return value if isinstance(value, str) else "".join(joined(item) for item in items)


@pytest.fixture
def http():
    with respx.mock(base_url="https://ppp-test.nuvei.com/ppp/api/withdrawal/") as router:
        yield router


@pytest.mark.parametrize("client_class", [Nuvei, AsyncNuvei])
def test_every_method_is_listed(client_class):
    service = client_class("mid", "sid", "k-secret", "test").withdrawals
    assert {name for name in dir(service) if not name.startswith("_")} == set(METHODS)


@pytest.mark.parametrize("method", METHODS)
async def test_signature(call, http, method):
    endpoint, _, fields = METHODS[method]
    route = http.post(f"{endpoint}.do").respond(json={"status": "SUCCESS"})

    await call("withdrawals", method, **backwards(fields))

    sent = json.loads(route.calls.last.request.content)
    assert {name: sent[name] for name in fields} == fields
    text = "midsid" + joined(fields) + sent["timeStamp"] + "k-secret"
    assert sent["checksum"] == hashlib.sha256(text.encode()).hexdigest()


async def test_country_is_sent_but_not_signed(call, http):
    route = http.post("getUserPaymentMethodNetDeposits.do").respond(json={"status": "SUCCESS"})
    await call("withdrawals", "get_payment_method_net_deposits", **NET_DEPOSIT, country="US")
    sent = json.loads(route.calls.last.request.content)
    assert sent["country"] == "US"
    assert sent["checksum"] == hashlib.sha256(f"midsidu-1USD-1{sent['timeStamp']}k-secret".encode()).hexdigest()


@pytest.mark.parametrize("method", METHODS)
async def test_only_lookups_are_repeated(make_call, http, monkeypatch, method):
    monkeypatch.setattr("nuvei.client.retry_delay", lambda attempt: 0.0)
    endpoint, read_only, fields = METHODS[method]
    route = http.post(f"{endpoint}.do").mock(side_effect=[httpx.ReadTimeout("slow")] * 3)
    with pytest.raises(TransportError):
        await make_call(max_retries=2)("withdrawals", method, **fields)
    assert route.call_count == (3 if read_only else 1)


@pytest.mark.parametrize(
    ("status", "code", "error"),
    [
        ("ERROR", "20018", APIError),
        ("Error", "20018", APIError),
        ("ERROR", "9000", AuthenticationError),
    ],
)
async def test_errors(call, http, status, code, error):
    """The reference spells the status "Error"; the sandbox sends "ERROR" and the code as text."""
    http.post("approveRequest.do").respond(json={"status": status, "errCode": code, "reason": "refused"})
    with pytest.raises(error, match="refused") as caught:
        await call("withdrawals", "approve_request", **REQUEST)
    assert type(caught.value) is error
    assert caught.value.err_code == int(code)
