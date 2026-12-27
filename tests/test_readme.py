"""Runs the README's 3D Secure examples, because merchants copy them."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

import pytest
import respx

from nuvei import Nuvei

README = (Path(__file__).parent.parent / "README.md").read_text(encoding="utf-8")
FLOW = README.split("### Flow 3:")[1].split("### Flow 4:")[0]
PAYMENT_FLOW, AUTHENTICATION_FLOW = re.findall(r"```python\n(.*?)```", FLOW, re.DOTALL)


def response(transaction_id: str, status: str, **three_d: str) -> dict[str, Any]:
    return {
        "status": "SUCCESS", "errCode": 0, "transactionId": transaction_id, "transactionStatus": status,
        "paymentOption": {"card": {"threeD": three_d}},
    }


@pytest.fixture
def http():
    with respx.mock(base_url="https://ppp-test.nuvei.com/ppp/api/v1/") as router:
        router.post("getSessionToken.do").respond(json={"status": "SUCCESS", "errCode": 0, "sessionToken": "tok"})
        router.post("initPayment.do").respond(json=response("init-1", "APPROVED", version="2.2.0", v2supported="true"))
        yield router


@pytest.fixture
def namespace():
    with Nuvei("mid", "sid", "secret", "test") as client:
        yield {"client": client}


def sent(route: respx.Route) -> list[dict[str, Any]]:
    return [json.loads(call.request.content) for call in route.calls]


@pytest.mark.parametrize("challenged", [True, False])
def test_payment_flow(http, namespace, challenged):
    responses = [response("pay-1", "REDIRECT"), response("pay-2", "APPROVED")] if challenged else [
        response("pay-1", "APPROVED")
    ]
    route = http.post("payment.do")
    route.side_effect = [respx.MockResponse(json=body) for body in responses]

    exec(PAYMENT_FLOW, namespace)

    assert namespace["payment"]["transactionStatus"] == "APPROVED"
    requests = sent(route)
    assert [r["relatedTransactionId"] for r in requests] == ["init-1", "pay-1"][: len(responses)]
    assert ["threeD" in r["paymentOption"]["card"] for r in requests] == [True, False][: len(responses)]


def test_authentication_only_flow(http, namespace, capsys):
    http.post("payment.do").respond(json=response("pay-1", "APPROVED"))
    authorize = http.post("authorize3d.do").respond(json=response("auth-1", "REDIRECT"))
    verify = http.post("verify3d.do").respond(json=response("verify-1", "APPROVED", eci="5", cavv="cavv-value"))

    exec(PAYMENT_FLOW, namespace)
    exec(AUTHENTICATION_FLOW, namespace)

    assert sent(authorize)[0]["relatedTransactionId"] == "init-1"
    assert sent(verify)[0]["relatedTransactionId"] == "auth-1"
    assert "threeD" not in sent(verify)[0]["paymentOption"]["card"]
    assert capsys.readouterr().out == "5 cavv-value\n"
