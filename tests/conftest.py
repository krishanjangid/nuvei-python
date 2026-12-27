"""Shared fixtures for Nuvei SDK tests."""

from __future__ import annotations

import inspect
from typing import Any
from unittest.mock import MagicMock

import pytest
import respx

from nuvei import Nuvei
from nuvei.client import AsyncNuvei


def _ok_response(extra: dict[str, Any] | None = None) -> dict[str, Any]:
    """Build a standard success response body."""
    body: dict[str, Any] = {
        "status": "SUCCESS",
        "errCode": 0,
        "reason": "",
        "version": "1.0",
    }
    if extra:
        body.update(extra)
    return body


@pytest.fixture
def client():
    """Synchronous Nuvei client with a mocked HTTP transport."""
    c = Nuvei(
        merchant_id="test_mid",
        merchant_site_id="123456",
        merchant_secret_key="test_secret_key",
        environment="test",
    )
    yield c
    c.close()


@pytest.fixture
def async_client():
    """Asynchronous Nuvei client."""
    return AsyncNuvei(
        merchant_id="test_mid",
        merchant_site_id="123456",
        merchant_secret_key="test_secret_key",
        environment="test",
    )


@pytest.fixture
def mock_request(client, monkeypatch):
    """Patch the sync client's ``request`` method to return a configurable response."""
    response_data = _ok_response({"sessionToken": "tok_abc123"})
    mock = MagicMock(return_value=response_data)
    monkeypatch.setattr(client, "request", mock)
    return mock


@pytest.fixture
def make_ok_response():
    """Factory to build OK response dicts."""
    return _ok_response


@pytest.fixture(params=[Nuvei, AsyncNuvei], ids=["sync", "async"])
async def make_call(request: pytest.FixtureRequest):
    """Build a client of either kind and return a function that calls its service methods."""
    clients = []

    def _make(**options: Any):
        client = request.param("mid", "sid", "k-secret", "test", **options)
        clients.append(client)

        async def _call(service: str, method: str, **params: Any) -> dict[str, Any]:
            result = getattr(getattr(client, service), method)(**params)
            return await result if inspect.isawaitable(result) else result

        return _call

    yield _make
    for client in clients:
        closed = client.close()
        if inspect.isawaitable(closed):
            await closed


@pytest.fixture
def call(make_call):
    """Call a service method on either client: ``await call("payments", "payment", amount=...)``."""
    return make_call()


@pytest.fixture
def http():
    with respx.mock(base_url="https://ppp-test.nuvei.com/ppp/api/v1/") as router:
        yield router
