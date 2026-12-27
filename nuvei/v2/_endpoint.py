"""Endpoint definitions and service base classes for REST 2.0."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import Any, Protocol, Union

Number = Union[Decimal, int]


@dataclass(frozen=True)
class Endpoint:
    """One REST 2.0 operation, named by its ``operationId``.

    ``reports_transaction`` marks a lookup whose ``result.status`` is the status of the
    transaction it found, so ``"error"`` there does not mean the lookup failed.
    ``url_details`` marks a request that has an ``urlDetails`` field.
    """

    name: str
    method: str
    path: str
    read_only: bool = False
    reports_transaction: bool = False
    idempotent: bool = False
    url_details: bool = False


class Sender(Protocol):
    def _send(self, endpoint: Endpoint, **parts: Any) -> Any: ...


class Service:
    def __init__(self, client: Sender) -> None:
        self._client = client

    def _send(self, endpoint: Endpoint, **parts: Any) -> Any:
        return self._client._send(endpoint, **parts)


class AsyncService:
    def __init__(self, client: Sender) -> None:
        self._client = client

    async def _send(self, endpoint: Endpoint, **parts: Any) -> Any:
        return await self._client._send(endpoint, **parts)
