"""How each kind of value is signed. Expected texts are written out by hand."""

from __future__ import annotations

import hashlib
import json
import warnings
from decimal import Decimal
from enum import Enum
from typing import Any

import pytest
import respx

from nuvei import Nuvei, ValidationError

FIXED = {"clientRequestId": "req", "timeStamp": "20260101120000"}


class Status(str, Enum):
    ACTIVE = "ACTIVE"


def send(service: str, method: str, **params: Any) -> dict[str, Any]:
    """Call the method and return the JSON body that reached the network."""
    with respx.mock(assert_all_called=False) as router, Nuvei("M", "S", "KEY", "test") as client:
        route = router.post(url__startswith="https://ppp-test.nuvei.com/").respond(json={"status": "SUCCESS"})
        getattr(getattr(client, service), method)(**FIXED, **params)
        body: dict[str, Any] = json.loads(route.calls.last.request.content)
        return body


def sha256(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()


@pytest.mark.parametrize(
    ("service", "method", "params", "text"),
    [
        (
            "user_payment_options",
            "add_upo_apm",
            {"userTokenId": "u", "paymentMethodName": "apm", "apmData": {"email": "a@b.c", "account": "77"}},
            "MSureqapma@b.c7720260101120000KEY",
        ),
        (
            "user_payment_options",
            "edit_upo_apm",
            {"userTokenId": "u", "userPaymentOptionId": 9, "apmData": {"z": "1", "a": {"n": 2, "m": None}}},
            "MSureq91220260101120000KEY",
        ),
        ("subscriptions", "get_plans_list", {"planIds": ["101", "102"]}, "MS10110220260101120000KEY"),
        ("subscriptions", "get_plans_list", {"planStatus": Status.ACTIVE}, "MSACTIVE20260101120000KEY"),
        ("orders", "open_order", {"amount": 0, "currency": "USD"}, "MSreq0USD20260101120000KEY"),
        ("orders", "open_order", {"amount": Decimal("10.10"), "currency": "USD"}, "MSreq10.10USD20260101120000KEY"),
        ("orders", "open_order", {"amount": Decimal("1E+3"), "currency": "JPY"}, "MSreq1000JPY20260101120000KEY"),
        ("orders", "open_order", {"amount": "5", "currency": None}, "MSreq520260101120000KEY"),
    ],
)
def test_signed_text(service, method, params, text):
    assert send(service, method, **params)["checksum"] == sha256(text)


def test_decimals_are_sent_as_strings_at_any_depth():
    items = [{"name": "x", "price": Decimal("1.50"), "quantity": 1}]
    sent = send("orders", "open_order", amount=Decimal("1.50"), currency="USD", items=items)
    assert sent["amount"] == "1.50"
    assert sent["items"] == [{"name": "x", "price": "1.50", "quantity": 1}]


def test_caller_data_is_not_changed():
    items = [{"price": Decimal("1.50")}]
    send("orders", "open_order", amount="1.50", currency="USD", items=items)
    assert items == [{"price": Decimal("1.50")}]


def test_float_still_signs_what_is_sent_but_warns():
    with pytest.warns(DeprecationWarning, match="amount is a float"):
        sent = send("orders", "open_order", amount=10.10, currency="USD")
    assert sent["amount"] == 10.1
    assert sent["checksum"] == sha256("MSreq10.1USD20260101120000KEY")


def test_unsigned_fields_may_be_bool_or_float():
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        assert send("orders", "open_order", amount="1", currency="USD", extra=True, rate=1.5)["extra"] is True


@pytest.mark.parametrize("value", [True, False, object(), b"10", Decimal("NaN"), Decimal("Infinity")])
def test_values_that_cannot_be_signed_are_rejected_before_sending(value):
    with pytest.raises(ValidationError, match="amount"):
        send("orders", "open_order", amount=value, currency="USD")


def test_error_names_the_field_and_not_the_value():
    with pytest.raises(ValidationError) as caught:
        send("user_payment_options", "add_upo_apm", apmData={"iban": b"DE89370400440532013000"})
    assert "apmData.iban" in str(caught.value)
    assert "DE89" not in str(caught.value)


@pytest.mark.parametrize("value", [float("nan"), float("inf"), float("-inf"), Decimal("NaN"), Decimal("Infinity")])
@pytest.mark.parametrize(
    "params",
    [
        lambda value: {"amount": value},
        lambda value: {"items": [{"name": "shirt", "price": value}]},
    ],
)
def test_numbers_that_are_not_finite_are_refused(value, params):
    with pytest.raises(ValidationError, match="must be a finite number"):
        send("payments", "payment", sessionToken="tok", currency="USD", **params(value))
