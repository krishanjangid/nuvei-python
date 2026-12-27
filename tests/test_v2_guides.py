"""The requests in Nuvei's REST 2.0 guides, sent through the SDK and compared with its types.

``data/guide_requests_v2.json`` holds them by guide, with the placeholders filled in. Where a guide
shows only a fragment, it sits in a plain payment.
"""

from __future__ import annotations

import inspect
import json
import re
import sys
import typing
from collections.abc import Iterator
from decimal import Decimal
from pathlib import Path
from typing import Any

import httpx
import pytest

from nuvei.v2 import AsyncNuveiV2, NuveiV2

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT / "tools" / "coverage"))
import generate  # noqa: E402

GUIDES: dict[str, list[dict[str, Any]]] = json.loads(
    (ROOT / "tests" / "data" / "guide_requests_v2.json").read_text(encoding="utf-8"), parse_float=Decimal
)
CASES = [
    pytest.param(page, row, id=f"{page.split('/')[-1]}-{number}")
    for page, rows in GUIDES.items()
    for number, row in enumerate(rows)
]
QUESTIONS = (ROOT / "docs" / "rest2-open-questions.md").read_text(encoding="utf-8")

# Where a guide and Nuvei's OpenAPI file disagree. Each guide has a row in docs/rest2-open-questions.md.
DIFFERENCES = {
    "ach": {"buyerDetails.urlDetails", "buyerDetails.billingAddress.countryCode"},
    "click-to-pay": {
        "paymentOption.networkToken.providerData.merchantTransactionId",
        "paymentOption.networkToken.providerData.threeD",
    },
    "network-token-processing": {"paymentOption.networkTokens"},
    "payment-tokens": {"usageIntent"},
    "payout": {"isMoto"},
    "skrill-2": {"paymentOption.usageIntent"},
    "zero-authorization": {"paymentOption.card.store"},
}


def differences(value: Any, kind: Any, path: str = "") -> Iterator[str]:
    """Yield the path of everything in *value* that the type *kind* does not allow."""
    origin = typing.get_origin(kind)
    if hasattr(kind, "__required_keys__"):
        fields = typing.get_type_hints(kind)
        yield from (f"{path}{name}" for name in kind.__required_keys__ - set(value))
        for name, item in value.items():
            if name in fields:
                yield from differences(item, fields[name], f"{path}{name}.")
            else:
                yield f"{path}{name}"
    elif origin is typing.Literal:
        if value not in typing.get_args(kind):
            yield path.rstrip(".")
    elif origin is list:
        for item in value:
            yield from differences(item, typing.get_args(kind)[0], path)
    # The guides write booleans and whole numbers as strings.
    elif kind is bool:
        if value not in (True, False, "true", "false"):
            yield path.rstrip(".")
    elif kind is int:
        if not re.fullmatch(r"\d+", str(value)):
            yield path.rstrip(".")
    elif kind is str and not isinstance(value, str):
        yield path.rstrip(".")


@pytest.fixture(params=[NuveiV2, AsyncNuveiV2], ids=["sync", "async"])
def send(request):
    async def _send(row: dict[str, Any]) -> httpx.Request:
        sent: list[httpx.Request] = []

        def respond(received: httpx.Request) -> httpx.Response:
            sent.append(received)
            return httpx.Response(200, json={"result": {"status": "success"}})

        is_async = request.param is AsyncNuveiV2
        http = (httpx.AsyncClient if is_async else httpx.Client)(transport=httpx.MockTransport(respond))
        client = request.param(api_key="key", environment="test", http_client=http)
        group, name = row["call"].split(".")
        result = getattr(getattr(client, group), name)(*row["path"], row["request"])
        if inspect.isawaitable(result):
            await result
        return sent[0]

    return _send


@pytest.mark.parametrize(("page", "row"), CASES)
async def test_request_is_sent_as_the_guide_shows_it(send, page, row):
    request = await send(row)
    assert json.loads(request.content, parse_float=Decimal) == row["request"]
    assert all(part in request.url.path for part in row["path"])


@pytest.mark.parametrize("page", GUIDES)
def test_request_types_match_the_guide(page):
    found = set()
    for row in GUIDES[page]:
        group, name = row["call"].split(".")
        method = getattr(getattr(NuveiV2(api_key="key", environment="test"), group), name)
        body = getattr(sys.modules[method.__module__], method.__annotations__["body"])
        found |= set(differences(row["request"], body))
    assert found == DIFFERENCES.get(page.split("/")[-1], set())


@pytest.mark.parametrize("page", GUIDES)
def test_a_guide_that_differs_is_unverified(page):
    status = generate.page_status(page)[0]
    assert status in (generate.DONE, generate.UNVERIFIED)
    if page.split("/")[-1] in DIFFERENCES:
        assert status == generate.UNVERIFIED


def test_nothing_is_planned_and_every_unverified_row_has_a_question():
    pages = (ROOT / "tools" / "coverage" / "pages.txt").read_text(encoding="utf-8").split()
    status = {page: generate.page_status(page)[0] for page in pages}
    assert [page for page in pages if status[page] == generate.PLANNED] == []
    unverified = [page for page in pages if status[page] == generate.UNVERIFIED]
    unverified += [name for name, (state, _) in generate.REST2_NOTES.items() if state == generate.UNVERIFIED]
    assert [name for name in unverified if f"/{name}" not in QUESTIONS] == []
