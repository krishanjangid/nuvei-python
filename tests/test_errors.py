"""Which exception each failure raises, on both clients."""

from __future__ import annotations

import httpx
import pytest

from nuvei import (
    APIError,
    AuthenticationError,
    ConnectError,
    DeclinedError,
    InvalidRequestError,
    InvalidResponseError,
    NuveiError,
    ServerError,
    SessionExpiredError,
    TransportError,
    UnknownOutcomeError,
    is_approved,
)

MONEY = {"amount": "10.00", "currency": "USD"}


@pytest.mark.parametrize(
    ("code", "error"),
    [
        (1001, AuthenticationError),
        (1013, AuthenticationError),
        (1022, AuthenticationError),
        (1069, SessionExpiredError),
        (1019, InvalidRequestError),
        (1040, InvalidRequestError),
        (1041, InvalidRequestError),
        (1060, InvalidRequestError),
        (1066, InvalidRequestError),
        (1000, APIError),
        (0, APIError),
        ("1001", AuthenticationError),
    ],
)
async def test_nuvei_code_selects_the_error(call, http, code, error):
    http.post("payment.do").respond(json={"status": "ERROR", "errCode": code, "reason": "why"})

    with pytest.raises(APIError, match="payment failed: why") as caught:
        await call("payments", "payment", **MONEY)

    assert type(caught.value) is error
    assert (caught.value.err_code, caught.value.http_status) == (int(code), 200)


@pytest.mark.parametrize("body", [{"status": "ERROR"}, {"status": "ERROR", "errCode": "x", "reason": None}])
async def test_error_without_a_usable_code(call, http, body):
    http.post("payment.do").respond(json=body)

    with pytest.raises(APIError, match="Unknown error") as caught:
        await call("payments", "payment", **MONEY)

    assert caught.value.err_code == -1


async def test_any_session_token_failure_is_an_authentication_error(call, http):
    http.post("getSessionToken.do").respond(json={"status": "ERROR", "errCode": 1019, "reason": "bad"})

    with pytest.raises(AuthenticationError):
        await call("authentication", "get_session_token")


@pytest.mark.parametrize(("kwargs", "body"), [({"json": {"x": 1}}, {"x": 1}), ({}, None)])
async def test_server_error_is_an_unknown_outcome_and_an_api_error(call, http, kwargs, body):
    http.post("payment.do").respond(500, **kwargs)

    with pytest.raises(ServerError) as caught:
        await call("payments", "payment", **MONEY)

    error = caught.value
    assert isinstance(error, UnknownOutcomeError) and isinstance(error, APIError)
    assert (error.http_status, error.err_code, error.response_body) == (500, -1, body)


async def test_client_error_status_is_a_plain_api_error(call, http):
    http.post("payment.do").respond(403)

    with pytest.raises(APIError) as caught:
        await call("payments", "payment", **MONEY)

    assert not isinstance(caught.value, TransportError)
    assert caught.value.http_status == 403


@pytest.mark.parametrize("status", [400, 500])
async def test_nuvei_error_in_an_http_error_keeps_its_code(call, http, status):
    http.post("payment.do").respond(status, json={"status": "ERROR", "errCode": 1069, "reason": "Session expired"})

    with pytest.raises(SessionExpiredError) as caught:
        await call("payments", "payment", **MONEY)

    assert (caught.value.err_code, caught.value.http_status) == (1069, status)


@pytest.mark.parametrize(
    ("raised", "expected"),
    [
        (httpx.ConnectError, ConnectError),
        (httpx.ConnectTimeout, ConnectError),
        (httpx.PoolTimeout, ConnectError),
        (httpx.ProxyError, ConnectError),
        (httpx.ReadTimeout, UnknownOutcomeError),
        (httpx.WriteTimeout, UnknownOutcomeError),
        (httpx.ReadError, UnknownOutcomeError),
        (httpx.RemoteProtocolError, UnknownOutcomeError),
        (httpx.DecodingError, UnknownOutcomeError),
    ],
)
async def test_network_failure_says_whether_the_request_was_sent(call, http, raised, expected):
    route = http.post("payment.do").mock(side_effect=raised("down"))

    with pytest.raises(TransportError) as caught:
        await call("payments", "payment", **MONEY)

    assert type(caught.value) is expected
    assert route.call_count == 1


def test_non_json_answer_is_an_unknown_outcome():
    assert issubclass(InvalidResponseError, UnknownOutcomeError)


@pytest.mark.parametrize("status", ["DECLINED", "ERROR"])
async def test_raise_on_decline(make_call, http, status):
    body = {"status": "SUCCESS", "errCode": 0, "transactionStatus": status, "gwErrorCode": -1, "gwErrorReason": "Funds"}
    http.post("payment.do").respond(json=body)

    with pytest.raises(DeclinedError, match="Funds") as caught:
        await make_call(raise_on_decline=True)("payments", "payment", **MONEY)

    error = caught.value
    assert isinstance(error, NuveiError) and not isinstance(error, APIError)
    assert (error.transaction_status, error.gw_error_code, error.gw_error_reason) == (status, -1, "Funds")
    assert error.response_body == body


async def test_raise_on_decline_reads_the_p2p_result(make_call, http):
    http.post("p2pPayment.do").respond(json={"status": "SUCCESS", "errCode": 0, "operationStatus": "DECLINED"})

    with pytest.raises(DeclinedError, match="no reason given"):
        await make_call(raise_on_decline=True)("payments", "p2p_payment", **MONEY)


@pytest.mark.parametrize("status", ["APPROVED", "PENDING", "REDIRECT", None])
async def test_raise_on_decline_lets_other_results_through(make_call, http, status):
    body = {"status": "SUCCESS", "errCode": 0, "transactionStatus": status}
    http.post("payment.do").respond(json=body)

    assert await make_call(raise_on_decline=True)("payments", "payment", **MONEY) == body


async def test_raise_on_decline_does_not_apply_to_lookups(make_call, http):
    body = {"status": "SUCCESS", "errCode": 0, "transactionStatus": "DECLINED"}
    http.post("getPaymentStatus.do").respond(json=body)

    assert await make_call(raise_on_decline=True)("payments", "get_payment_status", session_token="t") == body


@pytest.mark.parametrize(
    ("response", "approved"),
    [
        ({"transactionStatus": "APPROVED"}, True),
        ({"operationStatus": "APPROVED"}, True),
        ({"transactionDetails": {"transactionStatus": "Approved"}}, True),
        ({"transactionStatus": "DECLINED"}, False),
        ({"transactionStatus": "PENDING", "transactionDetails": {"transactionStatus": "Approved"}}, False),
        ({"transactionDetails": None, "transactionStatus": 1}, False),
        ({}, False),
    ],
)
def test_is_approved(response, approved):
    assert is_approved(response) is approved
