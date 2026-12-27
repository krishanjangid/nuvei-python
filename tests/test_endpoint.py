"""Each endpoint is defined once and shared by both clients."""

from __future__ import annotations

import re
from collections import Counter
from pathlib import Path

import nuvei
from nuvei._endpoint import Service

SERVICES = Path(nuvei.__file__).parent / "services"


def test_each_endpoint_is_defined_once():
    source = "".join(path.read_text(encoding="utf-8") for path in SERVICES.glob("*.py"))
    names = Counter(re.findall(r'Endpoint\(\s*"([\w/]+)"', source))
    assert len(names) == 74
    assert [name for name, count in names.items() if count > 1] == []


def test_both_clients_use_the_same_service_classes():
    sync_client = nuvei.Nuvei("1", "2", "secret", "test")
    async_client = nuvei.AsyncNuvei("1", "2", "secret", "test")
    services = [name for name, value in vars(sync_client).items() if isinstance(value, Service)]
    assert len(services) == 14
    for name in services:
        assert type(getattr(sync_client, name)) is type(getattr(async_client, name))
