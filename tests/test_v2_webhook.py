"""Verification of REST 2.0 webhooks. The digests are made here, because Nuvei publishes no example."""

from __future__ import annotations

import base64
import hashlib
import hmac
import json
from decimal import Decimal
from typing import Any

import pytest

from nuvei import ConfigurationError
from nuvei.v2 import get_status, is_approved, verify_webhook

SECRET = "shared-secret"
NOW = 1_790_000_000
BODY = '{"merchantTransactionId": "order-é", "amount": 10.50, "result": {"status": "approved"}}'.encode()


@pytest.fixture(autouse=True)
def clock(monkeypatch):
    monkeypatch.setattr("nuvei.v2.webhook.time.time", lambda: NOW + 0.5)


def signed(body: bytes = BODY, secret: str = SECRET, timestamp: Any = NOW, as_hex: bool = False) -> dict[str, str]:
    body_hash = hashlib.sha256(body)
    joined = (body_hash.hexdigest().encode() if as_hex else body_hash.digest()) + str(timestamp).encode()
    digest = base64.b64encode(hmac.new(secret.encode(), joined, hashlib.sha256).digest()).decode()
    return {"X-Authentication-Timestamp": str(timestamp), "X-Authentication-Digest": digest}


@pytest.mark.parametrize("as_hex", [False, True])
def test_signed_webhook(as_hex):
    headers = signed(as_hex=as_hex)
    assert verify_webhook(BODY, headers, SECRET) is True
    assert verify_webhook(BODY.decode(), {key.lower(): value for key, value in headers.items()}, SECRET) is True


@pytest.mark.parametrize("as_hex", [False, True])
def test_changed_webhook(as_hex):
    headers = signed(as_hex=as_hex)
    assert verify_webhook(BODY.replace(b"10.50", b"99.50"), headers, SECRET) is False
    assert verify_webhook(BODY, headers, "other") is False
    assert verify_webhook(BODY, {**headers, "X-Authentication-Timestamp": str(NOW + 1)}, SECRET) is False


@pytest.mark.parametrize(("age", "valid"), [(299, True), (301, False), (-299, True), (-301, False)])
def test_timestamp_limit(age, valid):
    headers = signed(timestamp=NOW - age)
    assert verify_webhook(BODY, headers, SECRET) is valid
    assert verify_webhook(BODY, headers, SECRET, tolerance=600) is True


@pytest.mark.parametrize("timestamp", ["", "soon", "-5", "1e9", f"{NOW}.5", "9" * 5000, "١٧٩", None, [str(NOW)]])
def test_malformed_timestamp(timestamp):
    assert verify_webhook(BODY, {**signed(), "X-Authentication-Timestamp": timestamp}, SECRET) is False


@pytest.mark.parametrize("digest", ["", "é", "AAAA", None, 5, ["a"]])
def test_malformed_digest(digest):
    assert verify_webhook(BODY, {**signed(), "X-Authentication-Digest": digest}, SECRET) is False


@pytest.mark.parametrize("headers", [None, [], {}, {1: "a"}])
def test_missing_headers(headers):
    assert verify_webhook(BODY, headers, SECRET) is False


def test_header_sent_twice():
    headers = signed()
    assert verify_webhook(BODY, {**headers, "x-authentication-digest": "AAAA"}, SECRET) is False
    assert verify_webhook(BODY, {**headers, "x-authentication-digest": headers["X-Authentication-Digest"]}, SECRET)


@pytest.mark.parametrize("body", [None, {}, 5, "\ud800"])
def test_malformed_body(body):
    assert verify_webhook(body, signed(), SECRET) is False


@pytest.mark.parametrize("secret", ["", " ", None])
def test_empty_secret(secret):
    with pytest.raises(ConfigurationError, match="empty"):
        verify_webhook(BODY, signed(secret=""), secret)


def test_reading_a_webhook():
    event = json.loads(BODY, parse_float=Decimal)
    assert is_approved(event)
    assert get_status({"result": {"status": "updated"}}) == "updated"


@pytest.mark.parametrize(
    ("sent", "status"),
    [
        ("AUTHORIZEDONLY", "authorizedOnly"),
        ("authorizedOnly", "authorizedOnly"),
        ("SUCCESS", "success"),
        ("actionrequired", "actionRequired"),
        ("somethingNew", "somethingNew"),
        (None, ""),
        (5, ""),
    ],
)
def test_status_spelling(sent, status):
    assert get_status({"result": {"status": sent}}) == status


@pytest.mark.parametrize("response", [None, [], {}, {"result": None}, {"result": "approved"}])
def test_missing_status(response):
    assert get_status(response) == ""
