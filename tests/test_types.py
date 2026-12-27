from __future__ import annotations

import importlib
import inspect
import pkgutil
import re

import pytest

from nuvei import AsyncNuvei, Nuvei, services, types
from nuvei._endpoint import Endpoint
from nuvei.client import _ClientBase

from .shapes import problems, type_name
from .test_guides import CASES
from .test_services_withdrawals import METHODS

CLIENT = Nuvei("1", "2", "secret", "test")
CLIENT._send = lambda endpoint, params: endpoint.name  # type: ignore[assignment,method-assign,return-value]
ENDPOINTS = {
    value.name: value
    for module in pkgutil.iter_modules(services.__path__)
    for value in vars(importlib.import_module(f"{services.__name__}.{module.name}")).values()
    if isinstance(value, Endpoint)
}
REQUESTS = [
    *(param.values for param in CASES if not param.values[0].startswith("paze.")),
    *((f"withdrawals.{name}", request) for name, (_, _, request) in METHODS.items()),
]


@pytest.mark.parametrize("client_class", [Nuvei, AsyncNuvei])
def test_constructors_list_every_option(client_class):
    shared = inspect.signature(_ClientBase.__init__).parameters
    own = dict(inspect.signature(client_class.__init__).parameters)
    assert own.pop("http_client").kind is inspect.Parameter.KEYWORD_ONLY
    assert own == dict(shared)


@pytest.mark.parametrize("name", ENDPOINTS)
def test_signed_fields_are_in_the_types(name):
    shape = getattr(types, type_name(name, "Request"), None)
    if shape is None:
        return
    signed = {field.split(".")[0] for field in ENDPOINTS[name].checksum or ()} - {"secretKey", "merchantSecretKey"}
    assert signed <= set(shape.__annotations__)
    if name.startswith("withdrawal/"):
        # Nuvei signs every field of these, so a name that is not signed would be refused.
        unsigned = set(shape.__annotations__) - set(types.ClientFields.__annotations__) - signed
        assert unsigned <= {"country"}


def test_each_type_belongs_to_an_endpoint():
    names = {type_name(name, suffix) for name in ENDPOINTS for suffix in ("Request", "Response")}
    found = {name for name in vars(types) if re.fullmatch(r"[A-Z]\w*(Request|Response)", name)}
    assert len(found) > 100
    assert found <= names


@pytest.mark.parametrize(("call", "request_body"), REQUESTS)
def test_requests_match_the_types(call, request_body):
    service, method = call.split(".")
    endpoint = getattr(getattr(CLIENT, service), method)(**request_body)
    assert problems(request_body, type_name(endpoint, "Request")) == []


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ({"currency": "USD", "amount": "1"}, []),
        ({"currency": 1, "amount": "1"}, [".currency: int instead of str"]),
        ({"currency": "USD", "amount": 1.5}, [".amount: float instead of Amount"]),
        ({"currency": "USD", "amount": "1", "new": 1}, [".new: not in OpenOrderRequest (int)"]),
        ({"currency": "USD", "amount": "1", "items": [{"nme": "x"}]}, [".items[].nme: not in Item (str)"]),
    ],
)
def test_shape_checker_finds_mistakes(value, expected):
    assert problems(value, "OpenOrderRequest") == expected
    assert problems({}, "CancelSubscriptionRequest") == [".subscriptionId: missing"]
