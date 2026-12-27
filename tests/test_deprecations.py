"""Deprecated names keep working and warn at the caller's line."""

from __future__ import annotations

import importlib
import warnings

import pytest

from nuvei import AsyncNuvei, Nuvei
from nuvei.v2 import AsyncNuveiV2, NuveiV2

CREDENTIALS = ("mid", "sid", "secret")


@pytest.mark.parametrize("client_class", [Nuvei, AsyncNuvei])
@pytest.mark.parametrize(
    ("options", "message"),
    [
        ({"request_validation": True}, "request_validation"),
        ({"request_validation": False}, "request_validation"),
        ({"auto_inject_ip": True}, "auto_inject_ip"),
        ({"environment": "int"}, "'int' environment"),
        ({"environment": "qa"}, "'qa' environment"),
    ],
)
def test_deprecated_client_options(client_class, options, message):
    with pytest.warns(DeprecationWarning, match=message) as caught:
        client = client_class(*CREDENTIALS, **{"environment": "test", **options})
    assert [warning.filename for warning in caught] == [__file__]
    for name in options.keys() - {"environment"}:
        assert getattr(client, name) is options[name]


@pytest.mark.parametrize("environment", ["test", "prod"])
def test_ordinary_client_does_not_warn(environment):
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        client = Nuvei(*CREDENTIALS, environment)
    assert (client.request_validation, client.auto_inject_ip) == (True, False)


@pytest.mark.parametrize(
    "create",
    [
        lambda: Nuvei(*CREDENTIALS),
        lambda: AsyncNuvei(*CREDENTIALS),
        lambda: NuveiV2(api_key="key"),
        lambda: AsyncNuveiV2(api_key="key"),
    ],
)
def test_leaving_out_the_environment_warns(create):
    with pytest.warns(DeprecationWarning, match="this client uses production") as caught:
        client = create()
    assert [warning.filename for warning in caught] == [__file__]
    assert "secure.safecharge.com" in repr(client) or "api.nuvei.com" in repr(client)


def test_secret_key_warns():
    client = Nuvei(*CREDENTIALS, "test")
    with pytest.warns(DeprecationWarning, match="merchant_secret_key") as caught:
        assert client.merchant_secret_key == "secret"
        client.merchant_secret_key = "new-secret"
        assert client.merchant_secret_key == "new-secret"
    assert [warning.filename for warning in caught] == [__file__] * 3


def test_session_token_warns():
    with pytest.warns(DeprecationWarning, match="session_token") as caught:
        assert Nuvei(*CREDENTIALS, "test").session_token is None
    assert caught[0].filename == __file__


@pytest.mark.parametrize("module", ["nuvei", "nuvei.constants"])
@pytest.mark.parametrize("name", ["COUNTRY_CODES", "CURRENCIES", "LOCALES"])
def test_constants_warn(module, name):
    with pytest.warns(DeprecationWarning, match=name) as caught:
        assert isinstance(getattr(importlib.import_module(module), name), frozenset)
    assert caught[0].filename == __file__


@pytest.mark.parametrize("module", ["nuvei", "nuvei.constants"])
def test_unknown_name_is_still_an_attribute_error(module):
    with pytest.raises(AttributeError, match="no attribute 'NOPE'"):
        _ = importlib.import_module(module).NOPE
