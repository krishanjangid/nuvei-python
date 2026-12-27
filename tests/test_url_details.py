"""Default ``urlDetails`` set once on the client."""

from __future__ import annotations

import hashlib
import json
from typing import Any

import pytest
import respx

from nuvei import AsyncNuvei, ConfigurationError, Nuvei

URLS = {
    "successUrl": "https://a.example/ok",
    "failureUrl": "https://a.example/fail",
    "pendingUrl": "https://a.example/wait",
    "backUrl": "https://a.example/back",
    "notificationUrl": "https://a.example/dmn",
}
DMN_ONLY = {"notificationUrl": URLS["notificationUrl"]}
MONEY = {"amount": "10.00", "currency": "USD"}


@pytest.fixture(params=[Nuvei, AsyncNuvei], ids=["sync", "async"])
def send(request):
    """Return ``send(url_details, "service.method", **params)``, which gives back the request body."""

    async def run(url_details: Any, name: str, **params: Any) -> dict[str, Any]:
        service, method = name.split(".")
        client = request.param("mid", "sid", "secret", "test", url_details=url_details)
        with respx.mock as router:
            route = router.post(url__startswith="https://ppp-test.nuvei.com/").respond(json={"status": "SUCCESS"})
            result = getattr(getattr(client, service), method)(**params)
            if request.param is AsyncNuvei:
                await result
                await client.close()
            else:
                client.close()
        return json.loads(route.calls.last.request.content)

    return run


@pytest.mark.parametrize(
    ("name", "expected"),
    [
        ("orders.open_order", URLS),
        ("payments.payment", URLS),
        ("payments.init_payment", URLS),
        ("payments.account_capture", URLS),
        ("payments.p2p_payment", URLS),
        ("three_d_secure.authorize3d", URLS),
        ("financial.settle_transaction", DMN_ONLY),
        ("financial.refund_transaction", DMN_ONLY),
        ("financial.void_transaction", DMN_ONLY),
        ("financial.payout", DMN_ONLY),
        ("advanced_apm.enroll_account", DMN_ONLY),
        ("advanced_apm.fund_account", DMN_ONLY),
        ("authentication.get_session_token", None),
        ("orders.update_order", None),
        ("users.create_user", None),
    ],
)
async def test_sent_only_where_documented(send, name, expected):
    assert (await send(URLS, name, **MONEY)).get("urlDetails") == expected


async def test_the_request_wins(send):
    given = {"notificationUrl": "https://b.example/dmn"}
    sent = await send(URLS, "payments.payment", **MONEY, urlDetails=given)
    assert sent["urlDetails"] == {**URLS, **given}
    assert given == {"notificationUrl": "https://b.example/dmn"}
    assert (await send(URLS, "payments.payment", **MONEY, urlDetails=None))["urlDetails"] is None


async def test_default_is_signed(send):
    sent = await send(DMN_ONLY, "financial.refund_transaction", **MONEY, clientUniqueId="r-1", relatedTransactionId="7")
    signed = ["mid", "sid", sent["clientRequestId"], "r-1", "10.00", "USD", "7", DMN_ONLY["notificationUrl"]]
    assert sent["checksum"] == hashlib.sha256("".join([*signed, sent["timeStamp"], "secret"]).encode()).hexdigest()


@pytest.mark.parametrize("unset", [None, {}, {"notificationUrl": None}])
async def test_unset_url_is_not_sent(send, unset):
    assert "urlDetails" not in await send(unset, "payments.payment", **MONEY)


@pytest.mark.parametrize(
    ("urls", "message"),
    [
        (
            {"notificationURL": "https://a.example"},
            "Unknown url_details field 'notificationURL'; use one of successUrl",
        ),
        ({"notificationUrl": ""}, "notificationUrl must be a URL or None"),
        ({"notificationUrl": 5}, "notificationUrl must be a URL or None"),
        ("https://a.example", "must be a dict"),
    ],
)
def test_mistakes_are_refused(urls, message):
    with pytest.raises(ConfigurationError, match=message):
        Nuvei("mid", "sid", "secret", "test", url_details=urls)
