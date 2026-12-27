"""Every operation in Nuvei's OpenAPI files has a method that sends the documented request."""

from __future__ import annotations

import inspect
import json
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs

import httpx
import pytest

from nuvei.v2 import AsyncNuveiV2, NuveiV2
from nuvei.v2._endpoint import AsyncService, Service

OPERATIONS = json.loads((Path(__file__).parent / "data" / "rest2_operations.json").read_text(encoding="utf-8"))
URLS = {"webhookUrl": "https://a.example/dmn", "successUrl": "https://a.example/ok"}
OPTIONS: dict[str, Any] = {"api_key": "key", "environment": "test", "url_details": URLS}
METHODS = [
    (group, name)
    for group, service in vars(NuveiV2(api_key="key", environment="test")).items()
    if isinstance(service, Service)
    for name, _ in inspect.getmembers(service, inspect.ismethod)
    if not name.startswith("_")
]


def arguments(method: Any) -> tuple[list[Any], dict[str, Any], dict[str, str]]:
    """Return positional and keyword arguments for *method*, and its path values by documented name."""
    positional: list[Any] = []
    keywords: dict[str, Any] = {}
    path = {}
    for name, parameter in inspect.signature(method).parameters.items():
        if name == "body":
            positional.append({"sent": "body"})
        elif name == "extra_body":
            keywords[name] = {"extra": "field"}
        elif parameter.kind is inspect.Parameter.KEYWORD_ONLY:
            keywords[name] = f"value-{name}"
        else:
            positional.append(f"value-{name}")
            path[name.replace("_", "-")] = f"value-{name}"
    return positional, keywords, path


def check(request: httpx.Request, keywords: dict[str, Any], path: dict[str, str]) -> tuple[str, str]:
    """Compare *request* with the documented operation and return which operation it is."""

    def matches(operation: dict[str, Any]) -> bool:
        url = operation["url"]
        for key, value in path.items():
            url = url.replace(f"{{{key}}}", value)
        return operation["method"] == request.method and url == str(request.url.copy_with(query=None))

    (operation,) = [operation for operation in OPERATIONS if matches(operation)]
    query = parse_qs(request.url.query.decode())
    assert sorted(query) == operation["query"]
    assert all(value == [f"value-{key.lower().replace('-', '_')}"] for key, value in query.items())
    if operation["headers"]:
        assert request.headers["idempotency-key"] == keywords["idempotency_key"]
    else:
        assert "idempotency-key" not in request.headers
        assert "idempotency_key" not in keywords
    assert request.headers["x-api-key"] == "key"
    expected = {"sent": "body", "extra": "field"} if operation["body"] else None
    if operation["urlDetails"]:
        expected = {**(expected or {}), "urlDetails": URLS}
    assert (json.loads(request.content) if request.content else None) == expected
    return operation["api"], operation["operationId"]


def send(group: str, name: str) -> tuple[str, str]:
    requests: list[httpx.Request] = []

    def respond(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        return httpx.Response(200, json={"result": {"status": "success"}})

    with httpx.Client(transport=httpx.MockTransport(respond)) as http:
        method = getattr(getattr(NuveiV2(http_client=http, **OPTIONS), group), name)
        positional, keywords, path = arguments(method)
        assert method(*positional, **keywords) == {"result": {"status": "success"}}
    return check(requests[0], keywords, path)


@pytest.mark.parametrize("group, name", METHODS)
def test_sync_request(group, name):
    send(group, name)


@pytest.mark.parametrize("group, name", METHODS)
async def test_async_request(group, name):
    requests: list[httpx.Request] = []

    def respond(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        return httpx.Response(200, json={"result": {"status": "success"}})

    async with httpx.AsyncClient(transport=httpx.MockTransport(respond)) as http:
        method = getattr(getattr(AsyncNuveiV2(http_client=http, **OPTIONS), group), name)
        positional, keywords, path = arguments(method)
        assert await method(*positional, **keywords) == {"result": {"status": "success"}}
    check(requests[0], keywords, path)


def test_every_operation_has_one_method():
    expected = sorted((operation["api"], operation["operationId"]) for operation in OPERATIONS)
    assert len(expected) == 49
    assert sorted(send(group, name) for group, name in METHODS) == expected


def test_both_clients_have_the_same_methods():
    client = AsyncNuveiV2(api_key="key", environment="test")
    services = {group: service for group, service in vars(client).items() if isinstance(service, AsyncService)}
    for group, name in METHODS:
        sync = getattr(getattr(NuveiV2(api_key="key", environment="test"), group), name)
        assert inspect.signature(getattr(services[group], name)) == inspect.signature(sync)
