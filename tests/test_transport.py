"""Timeouts, retries, base URL and caller-supplied httpx clients."""

from __future__ import annotations

import asyncio
import inspect
import json
import time

import httpx
import pytest
import respx

from nuvei import AsyncNuvei, ConfigurationError, ConnectError, Nuvei, NuveiError, TransportError, UnknownOutcomeError
from nuvei._transport import retry_delay

from .test_http import ENDPOINTS

OK = {"status": "SUCCESS", "errCode": 0}
CREDENTIALS = ("mid", "sid", "secret", "test")

# Written by hand so that a wrong flag in the SDK fails here.
LOOKUPS = {
    "getPaymentStatus",
    "getMcpRates",
    "getDccDetails",
    "getPayoutStatus",
    "getOrderDetails",
    "getCardDetails",
    "getUserDetails",
    "getUserUPOs",
    "getMerchantPaymentMethods",
    "getPlansList",
    "getSubscriptionsList",
    "getSubscriptionPlans",
    "getAccountDetails",
    "getTransactionDetails",
    "getRegisteredGooglePayDomains",
    "getClientInfo",
}


@pytest.fixture(autouse=True)
def delays(monkeypatch):
    """Record retry delays instead of waiting."""
    recorded: list[float] = []

    async def _sleep(seconds: float) -> None:
        recorded.append(seconds)

    monkeypatch.setattr(time, "sleep", recorded.append)
    monkeypatch.setattr(asyncio, "sleep", _sleep)
    return recorded


@pytest.mark.parametrize("failure", [httpx.ConnectError("down"), httpx.ReadTimeout("slow"), httpx.Response(503)])
@pytest.mark.parametrize(("service", "method", "params", "endpoint"), ENDPOINTS, ids=[e[1] for e in ENDPOINTS])
async def test_only_lookups_are_repeated(make_call, http, service, method, params, endpoint, failure):
    route = http.post(f"{endpoint}.do").mock(side_effect=[failure] * 3)

    with pytest.raises(TransportError):
        await make_call(max_retries=2)(service, method, **params)

    assert route.call_count == (3 if endpoint in LOOKUPS else 1)


async def test_no_retries_by_default(call, http):
    route = http.post("getUserUPOs.do").mock(side_effect=httpx.ConnectError("down"))
    with pytest.raises(ConnectError):
        await call("user_payment_options", "get_user_upos", userTokenId="u")
    assert route.call_count == 1


async def test_retry_succeeds_with_a_new_request_id_and_checksum(make_call, http, delays):
    route = http.post("getUserUPOs.do").mock(side_effect=[httpx.ReadTimeout("slow"), httpx.Response(200, json=OK)])

    assert await make_call(max_retries=2)("user_payment_options", "get_user_upos", userTokenId="u") == OK

    first, second = (json.loads(call.request.content) for call in route.calls)
    assert first["clientRequestId"] != second["clientRequestId"]
    assert first["checksum"] != second["checksum"]
    assert len(delays) == 1


async def test_retry_keeps_the_callers_request_id(make_call, http):
    route = http.post("getPayoutStatus.do").mock(side_effect=[httpx.Response(502), httpx.Response(200, json=OK)])
    await make_call(max_retries=1)("financial", "get_payout_status", clientRequestId="mine")
    assert [json.loads(call.request.content)["clientRequestId"] for call in route.calls] == ["mine", "mine"]


@pytest.mark.parametrize(
    "response",
    [
        httpx.Response(200, json={"status": "ERROR", "errCode": 1001}),
        httpx.Response(403, html="<html>blocked</html>"),
        httpx.Response(200, html="<html>login</html>"),
    ],
)
async def test_an_answer_that_will_not_change_is_not_repeated(make_call, http, response):
    route = http.post("getUserUPOs.do").mock(return_value=response)
    with pytest.raises(NuveiError):
        await make_call(max_retries=2)("user_payment_options", "get_user_upos", userTokenId="u")
    assert route.call_count == 1


@pytest.mark.parametrize(("attempt", "low", "high"), [(0, 0.5, 1), (1, 1, 2), (3, 4, 8), (5000, 4, 8)])
def test_retry_delay_grows_to_a_limit(attempt, low, high):
    assert all(low <= retry_delay(attempt) <= high for _ in range(50))


@pytest.mark.parametrize("value", [-1, 1.5, "2", True, None])
def test_invalid_max_retries(value):
    with pytest.raises(ConfigurationError, match="max_retries"):
        Nuvei(*CREDENTIALS, max_retries=value)


@pytest.mark.parametrize(
    ("options", "expected"),
    [
        ({}, {"connect": 30.0, "read": 30.0}),
        ({"timeout": 5}, {"connect": 5, "read": 5}),
        ({"timeout": httpx.Timeout(20, connect=2)}, {"connect": 2, "read": 20}),
    ],
)
async def test_timeout_reaches_the_request(make_call, http, options, expected):
    route = http.post("payment.do").respond(json=OK)
    await make_call(**options)("payments", "payment", amount="1", currency="USD")
    sent = route.calls.last.request.extensions["timeout"]
    assert {key: sent[key] for key in expected} == expected


@pytest.mark.parametrize(("options", "expected"), [({}, 7), ({"timeout": 3}, 3)])
def test_own_client_keeps_its_timeout_and_stays_open(http, options, expected):
    route = http.post("payment.do").respond(json=OK)
    with httpx.Client(timeout=7) as own:
        with Nuvei(*CREDENTIALS, http_client=own, **options) as client:
            client.payments.payment(amount="1", currency="USD")
        assert not own.is_closed
    assert route.calls.last.request.extensions["timeout"]["read"] == expected


async def test_own_async_client_stays_open(http):
    http.post("payment.do").respond(json=OK)
    async with httpx.AsyncClient() as own:
        async with AsyncNuvei(*CREDENTIALS, http_client=own) as client:
            await client.payments.payment(amount="1", currency="USD")
        assert not own.is_closed


def test_a_payment_is_not_sent_again_after_a_redirect(http):
    route = http.post("payment.do").respond(307, headers={"location": "https://ppp-test.nuvei.com/ppp/api/v1/other"})
    with httpx.Client(follow_redirects=True) as own, pytest.raises(NuveiError):
        Nuvei(*CREDENTIALS, http_client=own).payments.payment(amount="1", currency="USD")
    assert route.call_count == 1


@pytest.mark.parametrize("client_class", [Nuvei, AsyncNuvei])
async def test_closed_client_raises_an_sdk_error(client_class):
    client = client_class(*CREDENTIALS)
    closed = client.close()
    if inspect.isawaitable(closed):
        await closed
    with pytest.raises(NuveiError, match="closed"):
        result = client.payments.payment(amount="1", currency="USD")
        if inspect.isawaitable(result):
            await result


@pytest.mark.parametrize("base_url", ["https://proxy.example.com/", "http://localhost:8080", "http://[::1]:80"])
def test_base_url_replaces_the_host(base_url):
    with respx.mock() as router, Nuvei(*CREDENTIALS, base_url=base_url) as client:
        route = router.post(f"{base_url.rstrip('/')}/ppp/api/v1/payment.do").respond(json=OK)
        client.payments.payment(amount="1", currency="USD")
    assert route.called


@pytest.mark.parametrize(
    "base_url",
    [
        "http://secure.safecharge.com",
        "secure.safecharge.com",
        "ftp://x.com",
        "",
        "https://",
        "https://u:p@x.com",
        "https://x.com?a=1",
        "http://[bad",
        5,
    ],
)
def test_unsafe_base_url_is_rejected(base_url):
    with pytest.raises(ConfigurationError, match="base_url"):
        Nuvei(*CREDENTIALS, base_url=base_url)


def test_read_timeout_is_an_unknown_outcome(http):
    http.post("payment.do").mock(side_effect=httpx.ReadTimeout("slow"))
    with pytest.raises(UnknownOutcomeError), Nuvei(*CREDENTIALS) as client:
        client.payments.payment(amount="1", currency="USD")
