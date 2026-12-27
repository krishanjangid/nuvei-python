"""Endpoint definitions and the service base class shared by both clients."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from typing import Any, Generic, Protocol, TypeVar

ResultT = TypeVar("ResultT")
ResultT_co = TypeVar("ResultT_co", covariant=True)

NOTIFICATION_URL = ("notificationUrl",)
ALL_URLS = ("successUrl", "failureUrl", "pendingUrl", "backUrl", *NOTIFICATION_URL)


@dataclass(frozen=True)
class Endpoint:
    """One REST 1.0 endpoint.

    ``checksum`` lists the signed fields in order, or is *None* for an unsigned endpoint.
    ``read_only`` means the call moves no money and creates nothing.
    ``urls`` lists the ``urlDetails`` fields that the client's defaults may fill in.
    """

    name: str
    checksum: Sequence[str] | None = None
    credentials: bool = True
    read_only: bool = False
    method: str = "POST"
    urls: Sequence[str] = ()


class Sender(Protocol[ResultT_co]):
    """What a service needs from its client."""

    def _send(self, endpoint: Endpoint, params: dict[str, Any]) -> ResultT_co: ...


class Service(Generic[ResultT]):
    """Base for service classes.

    ``ResultT`` is the response dict on the sync client and an awaitable of it on
    the async client, so each endpoint method is written once.
    """

    def __init__(self, client: Sender[ResultT]) -> None:
        self._client = client

    def _send(self, endpoint: Endpoint, params: dict[str, Any]) -> ResultT:
        return self._client._send(endpoint, params)
