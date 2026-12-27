"""Run every script in examples/ against canned answers."""

from __future__ import annotations

import json
import runpy
import sys
import time
from pathlib import Path

import httpx
import pytest
import respx

EXAMPLES = Path(__file__).parent.parent / "examples"
KEYS = {
    "NUVEI_MERCHANT_ID": "test-merchant",
    "NUVEI_MERCHANT_SITE_ID": "test-site",
    "NUVEI_SECRET_KEY": "test-secret",
    "NUVEI_V2_API_KEY": "test-api-key",
    "NUVEI_V2_ENTITY_ID": "test-entity",
}
EXPECTED = {
    "async_sale": "Approved: 1001",
    "auth_settle": "Settle: APPROVED",
    "handle_unknown_outcome": "Approved 1001",
    "parse_dispute_event": "Amount: 45.24 EUR",
    "payment_page_link": "https://ppp-test.nuvei.com/ppp/purchase.do?",
    "payout": "Payout: APPROVED",
    "refund": "Refund of 6.00: APPROVED",
    "rest2_payment_beta": "Approved: 1001",
    "sale": "Approved: 1001",
    "saved_card": "Later payment: APPROVED",
    "three_d_secure": "Approved without a challenge: 1001",
    "verify_event_webhook": "Genuine: True\nAmount changed: False\nNo checksum header: False",
    "verify_payment_webhook": "Genuine: True\nAmount changed: False\nOrder changed: True",
    "void": "Void: APPROVED",
}


def answer(request: httpx.Request) -> httpx.Response:
    if "/ppp/api/v1/" not in request.url.path:
        return httpx.Response(200, json={"paymentId": "1001", "result": {"status": "approved"}})
    body = json.loads(request.content)
    endpoint = request.url.path.rsplit("/", 1)[-1]
    if endpoint == "payment.do" and request.extensions["timeout"]["read"] == 0.1:
        raise httpx.ReadTimeout("no answer", request=request)
    three_d = {"v2supported": "true", "version": "2.2.0"}
    if body.get("paymentOption", {}).get("card", {}).get("cardHolderName", "").startswith("CL-"):
        three_d["acsUrl"] = "https://bank.example.com/challenge"
    challenge = endpoint == "payment.do" and "acsUrl" in three_d
    return httpx.Response(
        200,
        json={
            "status": "SUCCESS",
            "errCode": 0,
            "sessionToken": "token",
            "transactionId": "1001",
            "transactionStatus": "REDIRECT" if challenge else "APPROVED",
            "authCode": "111",
            "paymentOption": {"userPaymentOptionId": "2001", "card": {"threeD": three_d}},
            "transactionDetails": {"transactionId": "1001", "transactionStatus": "Approved"},
        },
    )


@pytest.fixture
def run(monkeypatch, capsys):
    for name, value in KEYS.items():
        monkeypatch.setenv(name, value)
    monkeypatch.setattr(time, "sleep", lambda seconds: None)

    def run_script(name: str, *args: str) -> str:
        monkeypatch.setattr(sys, "argv", [f"{name}.py", *args])
        with respx.mock(assert_all_called=False) as router:
            router.route().mock(side_effect=answer)
            runpy.run_path(str(EXAMPLES / f"{name}.py"), run_name="__main__")
        return capsys.readouterr().out

    return run_script


def test_every_script_is_tested_and_listed():
    scripts = {path.stem for path in EXAMPLES.glob("*.py")}
    assert scripts == set(EXPECTED)
    readme = (EXAMPLES / "README.md").read_text(encoding="utf-8")
    assert not [name for name in scripts if f"({name}.py)" not in readme]


@pytest.mark.parametrize("name", sorted(EXPECTED))
def test_script_runs(run, name):
    assert EXPECTED[name] in run(name)


def test_three_d_secure_challenge(run):
    assert "Challenge needed" in run("three_d_secure", "challenge")
