"""The requests in Nuvei's guides, sent through the SDK.

``data/guide_requests.json`` holds them by guide, with the placeholders filled in. Where a guide
shows only a fragment, it sits in a plain payment.
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path
from typing import Any

import pytest

from tests.test_http import DOCUMENTED, SECRET, SIGNED_BUT_UNDOCUMENTED

sys.path.insert(0, str(Path(__file__).parent.parent / "tools" / "coverage"))
import generate  # noqa: E402

GUIDES: dict[str, list[dict[str, Any]]] = json.loads(
    (Path(__file__).parent / "data" / "guide_requests.json").read_text(encoding="utf-8")
)
CASES = [
    pytest.param(row["call"], row["request"], id=f"{page.split('/')[-1]}-{number}")
    for page, rows in GUIDES.items()
    for number, row in enumerate(rows)
]
ADDED = {"merchantId", "merchantSiteId", "clientRequestId", "timeStamp", "checksum", "sourceApplication", "webMasterId"}


@pytest.mark.parametrize(("name", "request_body"), CASES)
async def test_request_is_sent_as_the_guide_shows_it(call, http, name, request_body):
    route = http.post(url__regex=r".*").respond(json={"status": "SUCCESS", "errCode": 0})
    service, method = name.split(".")
    arguments = {"session_token": request_body["sessionToken"]} if service == "paze" else request_body
    await call(service, method, **arguments)

    request = route.calls.last.request
    sent = json.loads(request.content)
    assert {key: value for key, value in sent.items() if key in request_body or key not in ADDED} == request_body

    endpoint = request.url.path.rsplit("/", 1)[-1].removesuffix(".do")
    if endpoint not in DOCUMENTED:
        assert ("checksum" in sent) == (endpoint in SIGNED_BUT_UNDOCUMENTED)
        return
    values = {**sent, "merchantSecretKey": SECRET}
    text = "".join(values.get(field, "") for field in DOCUMENTED[endpoint]["fields"])
    assert sent["checksum"] == hashlib.sha256(text.encode()).hexdigest()


@pytest.mark.parametrize("page", GUIDES)
def test_tested_guides_are_not_planned(page):
    assert generate.page_status(page)[0] in (generate.DONE, generate.UNVERIFIED)
