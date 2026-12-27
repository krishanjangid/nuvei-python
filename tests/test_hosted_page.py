"""Signed links to Nuvei's Payment Page and withdrawal page."""

from __future__ import annotations

import hashlib
import re
from decimal import Decimal
from urllib.parse import parse_qsl

import pytest

from nuvei import AsyncNuvei, HostedPage, Nuvei, ValidationError, verify_webhook

DEPOSIT = {
    "total_amount": "10.00",
    "currency": "USD",
    "user_token_id": "u-1",
    "item_name_1": "Test product",
    "item_amount_1": Decimal("10.00"),
    "item_quantity_1": 1,
    "first_name": "José",
    "discount": "",
}
WITHDRAWAL = {
    "user_token": "auto",
    "user_token_id": "u-1",
    "wd_amount": "10.00",
    "wd_currency": "USD",
    "wd_min_amount": "1.00",
    "wd_max_amount": "20.00",
}
URLS = {
    name: f"https://a.example/{name}"
    for name in (
        "successUrl",
        "failureUrl",
        "pendingUrl",
        "backUrl",
        "notificationUrl",
    )
}


@pytest.fixture(params=[Nuvei, AsyncNuvei])
def client(request):
    return request.param("mid", "sid", "k-secret", "test")


@pytest.mark.parametrize(
    ("method", "fields", "action", "time_field", "time_pattern"),
    [
        (
            "payment_page",
            DEPOSIT,
            "https://ppp-test.nuvei.com/ppp/purchase.do",
            "time_stamp",
            r"\d{4}-\d\d-\d\d\.\d\d:\d\d:\d\d",
        ),
        (
            "withdrawal_page",
            WITHDRAWAL,
            "https://ppp-test.nuvei.com/ppp/withdrawal/withdraw.do",
            "timeStamp",
            r"\d{14}",
        ),
    ],
)
def test_link(client, method, fields, action, time_field, time_pattern):
    page = getattr(client, method)(**fields)

    address, _, query = page.url.partition("?")
    sent = parse_qsl(query, keep_blank_values=True, encoding="utf-8")
    assert address == page.action == action
    assert sent == list(page.fields.items())

    *signed, (name, checksum) = sent
    assert name == "checksum"
    assert checksum == hashlib.sha256(("k-secret" + "".join(v for _, v in signed)).encode()).hexdigest()
    values = dict(signed)
    assert {name: values[name] for name in fields} == {name: str(value) for name, value in fields.items()}
    assert (values["merchant_id"], values["merchant_site_id"]) == ("mid", "sid")
    assert (values["version"], values["encoding"]) == ("4.0.0", "UTF-8")
    assert re.fullmatch(time_pattern, values[time_field])
    assert "k-secret" not in page.url


def test_values_are_signed_in_the_order_sent():
    """Checked in the sandbox: the digest in Nuvei's Cashier guide does not match the string printed above it."""
    given = {"merchant_id": "1", "merchant_site_id": "2", "time_stamp": "2020-03-07.11:41:15", "currency": "USD"}
    page = Nuvei("mid", "sid", "Secret123", "prod").payment_page(**given)
    assert page.action == "https://secure.safecharge.com/ppp/purchase.do"
    text = "Secret123122020-03-07.11:41:15USD4.0.0UTF-8"
    assert page.fields["checksum"] == hashlib.sha256(text.encode()).hexdigest()


def test_default_urls():
    client = Nuvei("mid", "sid", "k-secret", "test", url_details=URLS)
    fields = client.payment_page(**DEPOSIT, success_url="https://b.example/ok", back_url=None).fields
    assert {name: value for name, value in fields.items() if name.endswith("_url")} == {
        "success_url": "https://b.example/ok",
        "error_url": URLS["failureUrl"],
        "pending_url": URLS["pendingUrl"],
        "notify_url": URLS["notificationUrl"],
    }
    fields = client.withdrawal_page(**WITHDRAWAL).fields
    assert {name: value for name, value in fields.items() if name.endswith("Url")} == {
        "successUrl": URLS["successUrl"],
        "failUrl": URLS["failureUrl"],
        "backUrl": URLS["backUrl"],
    }


@pytest.mark.parametrize(
    "bad",
    [
        {"total_amount": 10.5},
        {"total_amount": Decimal("NaN")},
        {"customData": {"a": "1"}},
        {"customData": ["1"]},
        {"skip_review_tab": True},
        {"first_name": "\ud800"},
        {"version": "3.0.0"},
        {"encoding": "ISO-8859-1"},
        {"checksum": "0" * 64},
    ],
)
def test_bad_values_are_refused(client, bad):
    with pytest.raises(ValidationError, match=next(iter(bad))):
        client.payment_page(**{**DEPOSIT, **bad})


def test_repr_hides_the_fields(client):
    page = client.payment_page(**DEPOSIT)
    assert isinstance(page, HostedPage)
    assert repr(page) == "HostedPage(action='https://ppp-test.nuvei.com/ppp/purchase.do')"


@pytest.mark.parametrize("name", ["PPP_TransactionID", "PPP_TransactionId", "ppp_TransactionId"])
def test_return_url(name):
    """The worked example, with its digest, from Nuvei's Payment Page quick start."""
    params = {
        "totalAmount": "115",
        "currency": "USD",
        "responseTimeStamp": "2007-11-13.13:22:34",
        name: "3453459",
        "Status": "APPROVED",
        "productId": "YourProduct",
        "advanceResponseChecksum": "4cf3573877655c9b84ae8040beb586d9bc69d09d33ee4f4b451027579aa3f586",
    }
    assert verify_webhook(params, "Secret123") is True
