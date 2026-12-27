"""List every operation in Nuvei's OpenAPI files, as the expected values for tests/test_v2_operations.py.

Kept apart from generate.py so that a mistake there cannot also be in the expected values.

Usage: python tools/openapi/list_operations.py FOLDER > tests/data/rest2_operations.json
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import yaml

operations = []
for source in sorted(Path(sys.argv[1]).expanduser().glob("*-API.yaml")):
    spec = yaml.safe_load(source.read_text(encoding="utf-8"))
    sandbox = next(server["url"] for server in spec["servers"] if server["description"] == "sandbox")
    for path, methods in spec["paths"].items():
        for method, operation in methods.items():
            parameters = operation.get("parameters", [])
            operations.append({
                "api": source.name,
                "operationId": operation["operationId"],
                "method": method.upper(),
                "url": sandbox + path,
                "query": sorted(p["name"] for p in parameters if p["in"] == "query"),
                "headers": sorted(p["name"] for p in parameters if p["in"] == "header"),
                "body": "requestBody" in operation,
            })
print(json.dumps(operations, indent=2))
