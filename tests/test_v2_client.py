"""Behaviour of the REST 2.0 clients that is shared by every operation."""

from __future__ import annotations

import json
import logging
import sys
from decimal import Decimal
from typing import Any

import httpx
import pytest

from nuvei import (
    APIError,
    AuthenticationError,
    ConfigurationError,
    ConnectError,
    DeclinedError,
    Environment,
    InvalidRequestError,
    InvalidResponseError,
    NuveiError,
    ServerError,
    StillProcessingError,
    UnknownOutcomeError,
    ValidationError,
)
from nuvei.v2 import AsyncNuveiV2, NuveiV2, is_approved
from nuvei.v2.types import accounts, orders, payments

CARD = "4111111111111111"
APPROVED = {"result": {"status": "approved"}, "paymentId": "pay-1"}


def failed(status: str, code: str, reason: str = "Some reason") -> dict[str, Any]:
    return {"result": {"status": status, "errors": {"code": code, "reason": reason}}}


class Server:
    """Plays back *replies* (a response, or an exception to raise) and keeps the requests."""

    def __init__(self, *replies: Any) -> None:
        self.replies = list(replies)
        self.requests: list[httpx.Request] = []

    def __call__(self, request: httpx.Request) -> httpx.Response:
        self.requests.append(request)
        reply = self.replies.pop(0)
        if isinstance(reply, Exception):
            raise reply
        return reply


def reply(status: int = 200, body: Any = APPROVED) -> httpx.Response:
    return httpx.Response(status, json=body)


@pytest.fixture(autouse=True)
def no_waiting(monkeypatch):
    monkeypatch.setattr("nuvei.v2.client.retry_delay", lambda attempt: 0.0)


@pytest.fixture(params=["sync", "async"])
def call(request):
    """Return ``call(server, "group.method", *args, **client_options)``, for both clients."""

    async def run(server: Server, name: str, *args: Any, keywords: Any = None, **options: Any) -> Any:
        group, method = name.split(".")
        options = {"api_key": "key", **options}
        if request.param == "sync":
            with httpx.Client(transport=httpx.MockTransport(server)) as http:
                client = NuveiV2(http_client=http, **{"environment": "prod", **options})
                return getattr(getattr(client, group), method)(*args, **(keywords or {}))
        async with httpx.AsyncClient(transport=httpx.MockTransport(server)) as http:
            async_client = AsyncNuveiV2(http_client=http, **{"environment": "prod", **options})
            return await getattr(getattr(async_client, group), method)(*args, **(keywords or {}))

    return run


class TestConfiguration:
    @pytest.mark.parametrize("client", [NuveiV2, AsyncNuveiV2])
    @pytest.mark.parametrize(
        "options",
        [
            {},
            {"api_key": "a", "access_token": "b"},
            {"api_key": ""},
            {"api_key": "a", "environment": "nope"},
            {"api_key": "a", "environment": Environment.QA},
            {"api_key": "a", "max_retries": -1},
            {"api_key": 5},
        ],
    )
    def test_invalid_options(self, client, options):
        with pytest.raises(ConfigurationError):
            client(**options)

    @pytest.mark.parametrize("name", ["api_key", "access_token"])
    @pytest.mark.parametrize("secret", ["hush\n", "hush hush", "hush\u20ac"])
    def test_a_bad_secret_is_not_in_the_error(self, name, secret):
        with pytest.raises(ConfigurationError) as caught:
            NuveiV2(**{name: secret})
        assert "hush" not in str(caught.value)

    def test_repr_hides_the_secret(self):
        assert repr(NuveiV2(api_key="hush", environment="prod")) == "NuveiV2(base_url='https://api.nuvei.com')"

    async def test_access_token(self, call):
        server = Server(reply())
        await call(server, "payments.create", {}, api_key=None, access_token="tok")
        assert server.requests[0].headers["authorization"] == "Bearer tok"
        assert "x-api-key" not in server.requests[0].headers

    async def test_base_url(self, call):
        server = Server(reply())
        await call(server, "payments.create", {}, base_url="https://proxy.example/nuvei/")
        assert str(server.requests[0].url) == "https://proxy.example/nuvei/payment-api/payments"

    async def test_timeout(self, call):
        server = Server(reply(), reply())
        await call(server, "payments.create", {}, timeout=7)
        await call(server, "payments.create", {})
        assert [request.extensions["timeout"]["read"] for request in server.requests] == [7, 5]

    async def test_closed_client(self):
        client = NuveiV2(api_key="key", environment="test")
        client.close()
        with pytest.raises(NuveiError, match="closed"):
            client.payments.create({})
        async with AsyncNuveiV2(api_key="key", environment="test") as async_client:
            pass
        with pytest.raises(NuveiError, match="closed"):
            await async_client.payments.create({})

    async def test_a_given_http_client_stays_open(self):
        with httpx.Client() as http:
            with NuveiV2(api_key="key", environment="test", http_client=http):
                pass
            assert not http.is_closed
        async with httpx.AsyncClient() as async_http:
            async with AsyncNuveiV2(api_key="key", environment="test", http_client=async_http):
                pass
            assert not async_http.is_closed


class TestRequests:
    async def test_amounts_are_exact_json_numbers(self, call):
        server = Server(reply())
        body = {
            "a": Decimal("10.10"),
            "b": Decimal("1E+3"),
            "c": 5,
            "d": [None, True, "\u20ac"],
            "e": (Decimal("0.1"),),
        }
        await call(server, "payments.create", body)
        assert server.requests[0].content == rb'{"a":10.10,"b":1000,"c":5,"d":[null,true,"\u20ac"],"e":[0.1]}'

    @pytest.mark.parametrize("value", [1.5, Decimal("NaN"), Decimal("Infinity"), {1, 2}, {1: "x"}, b"x"])
    async def test_values_that_cannot_be_sent(self, call, value):
        server = Server()
        with pytest.raises(ValidationError, match=r"body\.card\.x") as caught:
            await call(server, "payments.create", {"card": {"number": CARD, "x": value}})
        assert CARD not in str(caught.value)

    async def test_circular_data(self, call):
        body: dict[str, Any] = {}
        body["self"] = body
        with pytest.raises(ValidationError, match="nested too deeply"):
            await call(Server(), "payments.create", body, keywords={"extra_body": body})
        with pytest.raises(ValidationError):
            await call(Server(), "payments.create", body)

    async def test_path_values_are_escaped(self, call):
        server = Server(reply())
        await call(server, "payments.refund", "a/b?c", {})
        assert server.requests[0].url.raw_path == b"/payment-api/payments/a%2Fb%3Fc/refunds"

    @pytest.mark.parametrize("value", ["", ".", "..", None, 5, "\ud800"])
    async def test_path_values_that_cannot_be_sent(self, call, value):
        with pytest.raises(ValidationError, match="payment-id"):
            await call(Server(), "payments.refund", value, {})

    async def test_values_that_are_too_long(self, call):
        with pytest.raises(ValidationError):
            await call(Server(), "payments.refund", "a" * 70_000, {})

    @pytest.mark.skipif(not hasattr(sys, "set_int_max_str_digits"), reason="this Python has no limit")
    async def test_numbers_that_are_too_long(self, call):
        with pytest.raises(ValidationError):
            await call(Server(), "payments.create", {"amount": 10**5000})

    async def test_unset_query_values_are_left_out(self, call):
        server = Server(reply())
        keywords = {"from_date": "a", "to_date": "b", "response_date_sort": "CreateDate", "retrieve_files": False}
        await call(server, "disputes.get_disputes", "entity", keywords=keywords)
        assert dict(server.requests[0].url.params) == {**keywords, "retrieve_files": "false"}


class TestResponses:
    async def test_amounts_are_decimal(self, call):
        server = Server(httpx.Response(200, content=b'{"result":{"status":"approved"},"amount":0.10,"count":3}'))
        response = await call(server, "payments.create", {})
        assert (str(response["amount"]), response["count"]) == ("0.10", 3)

    @pytest.mark.parametrize("http_status", [200, 422, 500])
    async def test_a_decline_is_returned(self, call, http_status):
        body = failed("declined", "8400.1000")
        assert await call(Server(reply(http_status, body)), "payments.create", {}) == body
        assert not is_approved(body)

    @pytest.mark.parametrize("http_status", [200, 422, 500])
    async def test_raise_on_decline(self, call, http_status):
        body = failed("declined", "8400.1000")
        with pytest.raises(DeclinedError) as caught:
            await call(Server(reply(http_status, body)), "payments.create", {}, raise_on_decline=True)
        assert (caught.value.code, caught.value.transaction_status) == ("8400.1000", "DECLINED")
        assert caught.value.response_body == body

    @pytest.mark.parametrize("status", ["declined", "error"])
    async def test_looking_up_a_failed_transaction_is_not_a_failure(self, call, status):
        body = failed(status, "8400.1000")
        assert await call(Server(reply(200, body)), "orders.get_status", raise_on_decline=True) == body

    @pytest.mark.parametrize(
        "http_status, code, expected",
        [
            (400, "5000.1001", InvalidRequestError),
            (200, "5000.1001", InvalidRequestError),
            (401, "5300.1000", AuthenticationError),
            (403, "7500.1000", AuthenticationError),
            (200, "7400.1000", APIError),
            (500, "7000.1000", ServerError),
            (200, "5300.1003", StillProcessingError),
            (400, "5300.1003", StillProcessingError),
        ],
    )
    async def test_errors(self, call, http_status, code, expected):
        with pytest.raises(APIError) as caught:
            await call(Server(reply(http_status, failed("error", code))), "payments.create", {})
        error = caught.value
        assert type(error) is expected
        assert (error.code, error.reason, error.http_status) == (code, "Some reason", http_status)

    async def test_a_payment_still_being_processed_is_not_repeated(self, call):
        server = Server(reply(200, failed("error", "5300.1003")))
        with pytest.raises(UnknownOutcomeError) as caught:
            await call(server, "payments.create", {}, max_retries=3)
        assert len(server.requests) == 1
        assert caught.value.idempotency_key == server.requests[0].headers["idempotency-key"]

    async def test_a_refused_dispute_file_is_an_error(self, call):
        with pytest.raises(InvalidRequestError):
            await call(Server(reply(422, failed("declined", "5100.3600"))), "disputes.upload_file", "entity", {})

    async def test_status_is_read_in_any_case(self, call):
        with pytest.raises(InvalidRequestError):
            await call(Server(reply(200, failed("ERROR", "5100.3600"))), "disputes.upload_file", "entity", {})

    @pytest.mark.parametrize(
        "body",
        [
            {},
            {"result": None},
            {"result": {"errors": []}},
            {"result": {"errors": {"code": 5}}},
        ],
    )
    async def test_an_error_in_an_unknown_format(self, call, body):
        with pytest.raises(APIError) as caught:
            await call(Server(reply(404, body)), "payments.create", {})
        assert type(caught.value) is APIError
        assert caught.value.code is None

    @pytest.mark.parametrize("content", [b"<html>", b"[]", b'{"amount": 1e99999999999999999999}'])
    async def test_not_a_usable_json_object(self, call, content):
        with pytest.raises(InvalidResponseError):
            await call(Server(httpx.Response(200, content=content)), "payments.create", {})

    async def test_redirects_are_not_followed(self, call):
        server = Server(httpx.Response(307, headers={"location": "https://elsewhere.example"}))
        with pytest.raises(NuveiError):
            await call(server, "payments.create", {})
        assert len(server.requests) == 1

    @pytest.mark.parametrize(
        "response, expected",
        [
            (APPROVED, True),
            ({"result": {"status": "authorizedOnly"}}, True),
            ({"result": {"status": "pending"}}, False),
            ({"result": "approved"}, False),
            ({}, False),
            (None, False),
        ],
    )
    def test_is_approved(self, response, expected):
        assert is_approved(response) is expected


class TestRetries:
    async def test_the_key_is_generated_and_given_back(self, call):
        server = Server(httpx.ReadTimeout("slow"), httpx.ReadTimeout("slow"))
        keys = []
        for _ in range(2):
            with pytest.raises(UnknownOutcomeError) as caught:
                await call(server, "payments.create", {}, max_retries=3)
            keys.append(caught.value.idempotency_key)
        assert keys == [request.headers["idempotency-key"] for request in server.requests]
        assert keys[0] != keys[1]

    async def test_a_payment_that_was_not_sent_is_repeated_with_the_same_key(self, call):
        server = Server(httpx.ConnectError("down"), httpx.ConnectError("down"), reply())
        assert await call(server, "payments.create", {"a": 1}, max_retries=2) == APPROVED
        assert len({(r.headers["idempotency-key"], r.content) for r in server.requests}) == 1
        assert len(server.requests) == 3

    @pytest.mark.parametrize(
        "failure",
        [
            lambda: httpx.ReadTimeout("slow"),
            lambda: httpx.RemoteProtocolError("cut"),
            lambda: reply(500, failed("error", "7000.1000")),
            lambda: httpx.Response(503, text="busy"),
        ],
    )
    async def test_a_payment_with_an_unknown_outcome_is_not_repeated(self, call, failure):
        server = Server(failure())
        with pytest.raises(NuveiError):
            await call(server, "payments.create", {}, max_retries=3)
        assert len(server.requests) == 1

    async def test_a_write_without_a_key_is_never_repeated(self, call):
        server = Server(httpx.ConnectError("down"))
        with pytest.raises(ConnectError) as caught:
            await call(server, "disputes.upload_file", "entity", {}, max_retries=3)
        assert len(server.requests) == 1
        assert caught.value.idempotency_key is None

    async def test_a_lookup_is_repeated(self, call):
        server = Server(httpx.ReadTimeout("slow"), httpx.Response(503, text="busy"), reply())
        assert await call(server, "orders.get_status", max_retries=2) == APPROVED

    async def test_a_refused_lookup_is_not_repeated(self, call):
        server = Server(reply(400, failed("error", "5000.1001")))
        with pytest.raises(InvalidRequestError):
            await call(server, "orders.get_status", max_retries=2)
        assert len(server.requests) == 1

    @pytest.mark.parametrize("key", ["", "a b", "a\nb", 5])
    async def test_invalid_key(self, call, key):
        with pytest.raises(ValidationError, match="idempotency_key"):
            await call(Server(), "payments.create", {}, keywords={"idempotency_key": key})


async def test_nothing_secret_is_logged_or_raised(call, caplog):
    caplog.set_level(logging.DEBUG, logger="nuvei")
    server = Server(
        reply(),
        reply(400, failed("error", "5000.1001")),
        httpx.ConnectError("down"),
        httpx.ReadTimeout("slow"),
    )
    body = {"paymentOption": {"card": {"cardNumber": CARD, "cvv": "987"}}}
    messages = []
    for _ in range(4):
        try:
            await call(server, "payments.create", body, api_key="hush")
        except NuveiError as error:
            messages.append(repr(error))
    assert len(messages) == 3
    text = caplog.text + json.dumps(messages)
    assert caplog.records
    assert not [secret for secret in (CARD, "987", "hush") if secret in text]


class TestExtraBody:
    BODY = {"amount": 5, "paymentOption": {"store": "none", "networkToken": {"provider": "GooglePay", "token": "{}"}}}

    async def test_adds_fields_at_any_depth(self, call):
        server = Server(reply())
        extra = {"newField": ["x"], "paymentOption": {"networkToken": {"newField": Decimal("1.10")}}}
        await call(server, "payments.create", self.BODY, keywords={"extra_body": extra})
        assert server.requests[0].content == (
            b'{"amount":5,"paymentOption":{"store":"none","networkToken":'
            b'{"provider":"GooglePay","token":"{}","newField":1.10}},"newField":["x"]}'
        )
        assert "newField" not in self.BODY["paymentOption"]["networkToken"]

    @pytest.mark.parametrize(
        "extra, message",
        [
            ({"amount": 6}, r"extra_body\.amount is already set"),
            (
                {"paymentOption": {"networkToken": {"token": CARD}}},
                r"paymentOption\.networkToken\.token is already set",
            ),
            ({"paymentOption": None}, "is already set"),
            ({"new": 1.5}, r"body\.new is a float"),
            (["x"], "can only add fields to an object"),
        ],
    )
    async def test_refused(self, call, extra, message):
        with pytest.raises(ValidationError, match=message) as caught:
            await call(Server(), "payments.create", self.BODY, keywords={"extra_body": extra})
        assert CARD not in str(caught.value)


async def test_default_urls(call):
    server = Server(reply(), reply(), reply(), reply())
    defaults = {"webhookUrl": "https://a.example/dmn", "successUrl": "https://a.example/ok", "failureUrl": None}
    own = {"webhookUrl": "https://b.example/dmn"}
    await call(server, "payments.create", {}, url_details=defaults)
    await call(server, "payments.create", {"urlDetails": own}, url_details=defaults)
    await call(server, "payments.create", {}, url_details=defaults, keywords={"extra_body": {"urlDetails": own}})
    await call(server, "payments.create", {}, url_details={"webhookUrl": None})
    success = {"successUrl": "https://a.example/ok"}
    assert [json.loads(request.content) for request in server.requests] == [
        {"urlDetails": {"webhookUrl": "https://a.example/dmn", **success}},
        {"urlDetails": {**own, **success}},
        {"urlDetails": {**own, **success}},
        {},
    ]
    assert own == {"webhookUrl": "https://b.example/dmn"}


@pytest.mark.parametrize(
    ("urls", "message"),
    [
        (
            {"notificationUrl": "https://a.example"},
            "Unknown url_details field 'notificationUrl'; use one of webhookUrl",
        ),
        ({"webhookUrl": " "}, "webhookUrl must be a URL or None"),
        ("https://a.example", "must be a dict"),
    ],
)
def test_url_mistakes_are_refused(urls, message):
    with pytest.raises(ConfigurationError, match=message):
        NuveiV2(api_key="key", environment="test", url_details=urls)


def test_url_fields_are_the_same_in_every_api():
    assert list(payments.UrlDetails.__annotations__) == list(accounts.UrlDetails.__annotations__)
    assert list(payments.UrlDetails.__annotations__) == list(orders.UrlDetails.__annotations__)
