"""Generate the REST 2.0 types and service classes from Nuvei's OpenAPI files.

    python tools/openapi/generate.py ~/Downloads

The files come from https://docs.nuvei.com/api/v2/main/downloads. They are not kept
in this repository; specs.json records the version and hash each output came from.
Needs PyYAML and ruff.
"""

from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

import yaml

HERE = Path(__file__).parent
OUT = HERE.parent.parent / "nuvei" / "v2"
SCHEMA_REF = "#/components/schemas/"

# file name: (module, class prefix, {operationId: method name})
APIS: dict[str, tuple[str, str, dict[str, str]]] = {
    "Payments": (
        "payments",
        "Payments",
        {
            "postPayments": "create",
            "postPaymentsFingerprint": "submit_fingerprint",
            "postPaymentsChallenge": "submit_challenge",
            "postPaymentPaymentIdVoid": "void",
            "postPaymentPaymentIdVoidVoidIdVoid": "void_void",
            "postPaymentPaymentIdRefund": "refund",
            "postPaymentPaymentIdRefundRefundIdVoid": "void_refund",
            "postPaymentPaymentIdRefundRefundIdVoidVoidIdVoid": "void_refund_void",
            "postPaymentPaymentIdSettle": "settle",
            "postPaymentPaymentIdSettleSettleIdVoid": "void_settle",
            "postPaymentPaymentIdSettleSettleIdVoidVoidIdVoid": "void_settle_void",
            "postPaymentPaymentIdSettleSettleIdRefund": "refund_settle",
            "postPaymentPaymentIdSettleSettleIdRefundRefundIdVoid": "void_settle_refund",
            "postPaymentPaymentIdSettleSettleIdRefundRefundIdVoidVoidIdVoid": "void_settle_refund_void",
            "postRefund": "refund_unreferenced",
            "postPayout": "payout",
        },
    ),
    "Accounts": (
        "accounts",
        "Accounts",
        {
            "readBuyerPaymentTokens": "get_buyer_payment_tokens",
            "readBuyerPaymentTokenDetails": "get_buyer_payment_token",
            "readBuyerDetails": "get_buyer",
            "createOrUpdateBuyer": "create_or_update_buyer",
            "createPaymentToken": "create_payment_token",
            "readPaymentToken": "get_payment_token",
            "updatePaymentToken": "update_payment_token",
            "createTemporaryPaymentToken": "create_temporary_payment_token",
            "postAccountCaptures": "create_account_capture",
            "readEntityPaymentOptions": "get_payment_options",
            "postCardDetails": "get_card_details",
        },
    ),
    "SDKBackend": (
        "orders",
        "Orders",
        {
            "postOrder": "create",
            "patchOrder": "update",
            "getOrdersStatus": "get_status",
        },
    ),
    "Data": (
        "data",
        "Data",
        {
            "getTransactionDetails": "get_transaction",
            "getTransactions": "get_transactions",
        },
    ),
    "Disputes": (
        "disputes",
        "Disputes",
        {
            "getDisputesList": "get_disputes",
            "getDisputeDetails": "get_dispute",
            "postFiles": "upload_file",
            "postDisputeAction": "respond",
        },
    ),
    "Currency": ("currency", "Currency", {"getCurrencyRates": "get_rates"}),
    "Balances": (
        "balances",
        "Balances",
        {
            "getBalances": "get_balances",
            "getClosingBalances": "get_closing_balances",
        },
    ),
    "ApplePay": (
        "apple_pay",
        "ApplePay",
        {
            "getPaymentSession": "get_payment_session",
            "registerDomains": "register_domains",
            "unregisterDomains": "unregister_domains",
            "getMerchantDomains": "get_domains",
        },
    ),
    "GooglePay": (
        "google_pay",
        "GooglePay",
        {
            "getDomains": "get_domains",
            "registerDomains": "register_domains",
            "unregisterDomains": "unregister_domains",
            "getMerchantInfo": "get_merchant_info",
        },
    ),
    "PayPal": ("paypal", "PayPal", {"getVenmoMerchantInfo": "get_venmo_merchant_info"}),
    "Paze": ("paze", "Paze", {"getPazeClientInfo": "get_client_info"}),
}

PRIMITIVES = {"string": "str", "integer": "int", "boolean": "bool", "number": "Number"}


def snake(name: str) -> str:
    return re.sub(r"\W", "_", name).lower()


def class_name(name: str) -> str:
    return "".join(part[0].upper() + part[1:] for part in re.split(r"[-_]", name))


def quoted(text: str) -> str:
    return json.dumps(text, ensure_ascii=False)


class Types:
    """Turns the schemas of one file into TypedDicts and Literal aliases."""

    def __init__(self, schemas: dict[str, Any]) -> None:
        self.schemas = schemas
        self.aliases: dict[str, str] = {}
        self.classes: dict[str, str] = {}

    def resolve(self, schema: dict[str, Any]) -> tuple[str | None, dict[str, Any]]:
        if "$ref" not in schema:
            return None, schema
        name = schema["$ref"].removeprefix(SCHEMA_REF)
        return name, self.schemas[name]

    def merged(self, schema: dict[str, Any]) -> tuple[dict[str, Any], set[str]]:
        """Return all properties and required names, following ``allOf``."""
        _, schema = self.resolve(schema)
        properties: dict[str, Any] = {}
        required: set[str] = set()
        for part in schema.get("allOf", []):
            more, names = self.merged(part)
            properties.update(more)
            required |= names
        properties.update(schema.get("properties", {}))
        return properties, required | set(schema.get("required", []))

    def expression(self, schema: dict[str, Any], name: str) -> str:
        """Return the annotation for *schema*. *name* is used if it needs a type of its own."""
        ref, target = self.resolve(schema)
        name = class_name(ref) if ref else name
        if "enum" in target:
            self.aliases[name] = f"Literal[{', '.join(quoted(value) for value in target['enum'])}]"
            return name
        if target.get("type") == "array":
            return f"list[{self.expression(target['items'], name + 'Item')}]"
        if target.get("type") in PRIMITIVES:
            return PRIMITIVES[target["type"]]
        properties, required = self.merged(target)
        if not properties:
            extra = target.get("additionalProperties")
            return f"dict[str, {self.expression(extra, name + 'Value') if isinstance(extra, dict) else 'Any'}]"
        self.add_class(name, properties, required)
        return name

    def add_class(self, name: str, properties: dict[str, Any], required: set[str]) -> None:
        if name in self.classes:
            return
        self.classes[name] = ""  # Reserved first, because a schema can contain itself.
        unknown = required - properties.keys()
        if unknown:
            print(f"  note: {name} requires undefined {sorted(unknown)}")
        lines: dict[bool, list[str]] = {True: [], False: []}
        for key, value in properties.items():
            if not key.isidentifier():
                raise SystemExit(f"{name}.{key} is not a valid attribute name")
            note = "  # deprecated" if value.get("deprecated") else ""
            lines[key in required].append(f"    {key}: {self.expression(value, name + class_name(key))}{note}")
        base = "TypedDict"
        text = ""
        if lines[True] and lines[False]:
            base = f"_{name}Required"
            text = f"class {base}(TypedDict):\n" + "\n".join(lines[True]) + "\n\n\n"
            lines[True] = []
        total = "" if lines[True] else ", total=False"
        self.classes[name] = f"{text}class {name}({base}{total}):\n" + "\n".join(lines[True] or lines[False]) + "\n"


def parameter(name: str, annotation: str, required: bool) -> str:
    return f"{name}: {annotation}" if required else f"{name}: {annotation} | None = None"


def wrapped(prefix: str, items: list[str], suffix: str, indent: str) -> str:
    line = prefix + ", ".join(items) + suffix
    if len(line) <= 120 and "\n" not in line:
        return line
    return prefix + "\n" + "".join(f"{indent}    {item},\n" for item in items) + indent + suffix.lstrip()


def mapping(name: str, items: list[str]) -> str:
    text = f"{name}={{{', '.join(items)}}}"
    if len(text) <= 100:
        return text
    return f"{name}={{\n" + "".join(f"                {item},\n" for item in items) + "            }"


def reports_transaction(types: Types, response: dict[str, Any]) -> bool:
    """Return whether ``result.status`` is a transaction's status rather than the call's."""
    result = types.merged(response)[0].get("result", {})
    status = types.merged(result)[0].get("status", {})
    return "approved" in types.resolve(status)[1].get("enum", [])


def generate(source: Path, module: str, prefix: str, names: dict[str, str]) -> dict[str, Any]:
    raw = source.read_bytes()
    spec = yaml.safe_load(raw)
    types = Types(spec["components"]["schemas"])
    base_path = "/" + spec["servers"][0]["url"].rsplit("/", 1)[1]
    for server in spec["servers"]:
        assert server["url"].endswith(base_path), server["url"]
    found = {}
    endpoints, methods = [], []
    for path, operations in spec["paths"].items():
        for http_method, operation in operations.items():
            operation_id = operation["operationId"]
            method = names[operation_id]
            found[operation_id] = method
            parameters = operation.get("parameters", [])
            assert all(p["in"] in ("path", "query", "header") for p in parameters), operation_id
            assert [p["name"] for p in parameters if p["in"] == "header"] in ([], ["idempotency-key"]), operation_id
            idempotent = any(p["in"] == "header" for p in parameters)
            in_path = re.findall(r"{([^}]+)}", path)
            described = {p["name"]: p for p in parameters}
            success = next(code for code in operation["responses"] if code.startswith("2"))
            response = operation["responses"][success]["content"]["application/json"]["schema"]
            constant = method.upper()

            options = [quoted(operation_id), quoted(http_method.upper()), quoted(base_path + path)]
            if http_method == "get":
                options.append("read_only=True")
                if reports_transaction(types, response):
                    options.append("reports_transaction=True")
            if idempotent:
                options.append("idempotent=True")
            if "requestBody" in operation:
                schema = operation["requestBody"]["content"]["application/json"]["schema"]
                if "urlDetails" in types.merged(schema)[0]:
                    options.append("url_details=True")
            endpoints.append(wrapped(f"{constant} = Endpoint(", options, ")", ""))

            arguments = ["self"]
            for name in in_path:
                arguments.append(f"{snake(name)}: {types.expression(described[name]['schema'], class_name(name))}")
            call = [constant]
            if in_path:
                call.append(mapping("path", [f"{quoted(n)}: {snake(n)}" for n in in_path]))
            if "requestBody" in operation:
                body = operation["requestBody"]["content"]["application/json"]["schema"]
                arguments.append(f"body: {types.expression(body, prefix + 'Body')}")
                call += ["body=body", "extra_body=extra_body"]
            query = [p for p in parameters if p["in"] == "query"]
            keywords = [
                parameter(
                    snake(p["name"]),
                    types.expression(p["schema"], prefix + class_name(p["name"])),
                    bool(p.get("required")),
                )
                for p in sorted(query, key=lambda p: not p.get("required"))
            ]
            if query:
                call.append(mapping("query", [f"{quoted(p['name'])}: {snake(p['name'])}" for p in query]))
            if idempotent:
                keywords.append("idempotency_key: str | None = None")
                call.append("idempotency_key=idempotency_key")
            if "requestBody" in operation:
                keywords.append("extra_body: dict[str, Any] | None = None")
            if keywords:
                arguments += ["*", *keywords]
            returns = types.expression(response, prefix + "Response")
            summary = re.sub(r"\s+", " ", operation["summary"]).rstrip(".")
            methods.append((method, arguments, returns, call, f"{summary} (``{http_method.upper()} {path}``)."))
    if found != names:
        raise SystemExit(f"{source.name}: operations changed: {sorted(found.keys() ^ names.keys())}")

    title = f"{spec['info']['title']} {spec['info']['version']}"
    header = f'"""{title}. Generated by tools/openapi/generate.py; do not edit."""'
    aliases = [wrapped(f"{n} = Literal[", v[8:-1].split(", "), "]", "") for n, v in sorted(types.aliases.items())]
    body = "\n\n\n".join(text.rstrip("\n") for _, text in sorted(types.classes.items()))
    (OUT / "types").mkdir(exist_ok=True)
    (OUT / "types" / f"{module}.py").write_text(
        f"{header}\n\nfrom __future__ import annotations\n\nfrom typing import Any, Literal, TypedDict\n\n"
        "from .._endpoint import Number\n\n" + "\n".join(aliases) + "\n\n\n" + body + "\n",
        encoding="utf-8",
    )

    used = sorted(set(types.classes) | set(types.aliases))
    signatures = " ".join(" ".join([*arguments, returns]) for _, arguments, returns, _, _ in methods)
    imports = [name for name in used if re.search(rf"\b{name}\b", signatures)]
    text = (
        f"{header}\n\nfrom __future__ import annotations\n\nfrom typing import Any\n\n"
        "from .._endpoint import AsyncService, Endpoint, Number, Service\n"
        + wrapped(f"from ..types.{module} import (", imports, ")", "")
        + "\n\n"
        + "\n".join(endpoints)
        + "\n"
    )
    for name, base, define, wait in (
        (f"{prefix}Service", "Service", "def", ""),
        (f"Async{prefix}Service", "AsyncService", "async def", "await "),
    ):
        text += f'\n\nclass {name}({base}):\n    """{spec["info"]["title"]}."""\n'
        for method, arguments, returns, call, doc in methods:
            text += "\n" + wrapped(f"    {define} {method}(", arguments, f") -> {returns}:", "    ") + "\n"
            if len(doc) > 100:
                doc = doc.replace(" (``", "\n\n        ``", 1).replace("``).", "``\n        ")
            text += f'        """{doc}"""\n'
            text += wrapped(f"        result: {returns} = {wait}self._send(", call, ")", "        ") + "\n"
            text += "        return result\n"
    (OUT / "services").mkdir(exist_ok=True)
    (OUT / "services" / f"{module}.py").write_text(text, encoding="utf-8")
    print(f"{source.name}: {len(methods)} operations, {len(types.classes)} types")
    return {"version": spec["info"]["version"], "sha256": hashlib.sha256(raw).hexdigest(), "module": module}


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    folder = Path(sys.argv[1]).expanduser()
    manifest = {}
    for name, (module, prefix, names) in APIS.items():
        manifest[f"{name}-API.yaml"] = generate(folder / f"{name}-API.yaml", module, prefix, names)
    for package in ("types", "services"):
        (OUT / package / "__init__.py").write_text("", encoding="utf-8")
    subprocess.run([sys.executable, "-m", "ruff", "check", "--fix", "--quiet", str(OUT)], check=True)
    subprocess.run([sys.executable, "-m", "ruff", "format", "--quiet", str(OUT)], check=True)
    (HERE / "specs.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
