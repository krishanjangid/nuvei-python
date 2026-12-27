"""Write docs/coverage.md: every page and method in Nuvei's documentation, with its status in this SDK.

Usage: python tools/coverage/generate.py [--check]

The inputs beside this file were taken from Nuvei's sitemaps and API references.
Nuvei's site refuses scripted downloads, so refresh them by hand.
"""

from __future__ import annotations

import json
import re
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).parent
ROOT = HERE.parent.parent
OUTPUT = ROOT / "docs" / "coverage.md"
DOCS = "https://docs.nuvei.com"
REFERENCES = {"main": "main/indexMain_v1_0.html?json", "advanced": "advanced/indexAdvanced.html?json"}

DONE = "done"
PLANNED = "planned"
BROWSER = "out of scope: browser or mobile SDK"
PLUGIN = "out of scope: e-commerce plugin"
PANEL = "out of scope: Control Panel screen with no API"
REFERENCE = "out of scope: overview or reference text with nothing to implement"
SETUP = "out of scope: manual account or device setup"
PARTNER = "out of scope: a separate Nuvei API for partners and reporting"
LOCAL_METHOD = "out of scope: guide to local payment methods, not reviewed"

# Implemented methods that still have a known defect or an open question.
METHOD_NOTES = {
    "addUPOCreditCardByToken": (DONE, "Unverified: `billingAddress` order in the checksum"),
    "registerGooglePayDomains": (DONE, "Unverified: not run in the sandbox"),
    "googlePayMerchantInfoJwt": (DONE, "`google_pay.get_merchant_info`. Works in the sandbox, as a GET"),
}

UNLISTED_NOTES = {
    "getOrderDetails": (DONE, "Works in the sandbox"),
    "paymentCC": (DONE, "Still served in the sandbox; no payment was made with it"),
    "paymentAPM": (DONE, "Still served in the sandbox; no payment was made with it"),
    "dynamic3D": (DONE, "Still served in the sandbox; no payment was made with it"),
    "getSubscriptionPlans": (DONE, "Deprecated: the sandbox answers HTTP 404"),
}

# The longest matching prefix decides. A page that matches nothing is an error.
PAGE_RULES: dict[str, tuple[str, str]] = {
    "accept-payment": (REFERENCE, ""),
    "accept-payment/mobile-sdk": (BROWSER, ""),
    "accept-payment/payment-page": (DONE, "`payment_page`; the return URL with `verify_webhook`"),
    "accept-payment/payment-page/cashier/cashier-events-guide": (BROWSER, ""),
    "accept-payment/payment-page/cashier/withdrawal-guide": (DONE, "`withdrawal_page`"),
    "accept-payment/payment-page/cashier-demo-sites": (REFERENCE, ""),
    "accept-payment/self-track": (PLANNED, "Not reviewed yet"),
    "accept-payment/server-to-server": (REFERENCE, ""),
    "accept-payment/server-to-server/rest-1-0": (
        DONE,
        "3D Secure and plain payment flows. 3D Secure tested by the maintainer",
    ),
    "accept-payment/simply-connect": (BROWSER, ""),
    "accept-payment/web-sdk": (BROWSER, ""),
    "additional-links": (REFERENCE, ""),
    "additional-links/rest-2-0": (PLANNED, "REST 2.0 client"),
    "additional-links/rest-2-0/integration/testing-apis-with-postman": (REFERENCE, ""),
    "additional-links/rest-2-0/integration/testing-cards": (REFERENCE, ""),
    "additional-links/simply-connect-2-0-2": (BROWSER, ""),
    "additional-links/web-sdk-2-0": (BROWSER, ""),
    "alternative-payment-methods-apms": (REFERENCE, ""),
    "apms-overview": (LOCAL_METHOD, ""),
    "apms-overview/account-details-capture": (DONE, "`payments.account_capture`"),
    "apms-overview/handling-in-process-webview": (BROWSER, ""),
    "apms-overview/introduction-to-apms": (REFERENCE, ""),
    "asia-pacific-guides": (LOCAL_METHOD, ""),
    "control-panel": (PANEL, ""),
    "control-panel-docs": (PANEL, ""),
    "digital-wallets": (PLANNED, "Wallet payments"),
    "digital-wallets/apple-pay-guides/apple-pay-integrations/apple-pay-rest-api": (
        DONE,
        "`externalToken` in `payments.payment`. Tested by the maintainer",
    ),
    "digital-wallets/google-pay/google-pay-integration/google-pay-integration-3ds": (
        DONE,
        "`externalToken` in `payments.init_payment` and `payment`. Tested by the maintainer",
    ),
    "digital-wallets/apple-pay-guides/apple-pay-integrations/apple-pay-guide-checkout": (BROWSER, ""),
    "digital-wallets/apple-pay-guides/apple-pay-integrations/apple-pay-guide-web-sdk": (BROWSER, ""),
    "digital-wallets/apple-pay-guides/implementation": (BROWSER, ""),
    "digital-wallets/apple-pay-guides/registering-with-apple-pay": (SETUP, ""),
    "digital-wallets/google-pay/google-pay-integration/google-pay-android": (BROWSER, ""),
    "digital-wallets/google-pay/google-pay-integration/google-pay-guide-checkout-sdk": (BROWSER, ""),
    "digital-wallets/google-pay/google-pay-integration/google-pay-guide-web-sdk": (BROWSER, ""),
    "europe-guides": (LOCAL_METHOD, ""),
    "features": (PLANNED, "Not reviewed yet"),
    "features/3d-secure": (PLANNED, "3D Secure variants"),
    "features/3d-secure/3ds-explained": (REFERENCE, ""),
    "features/3d-secure/3ds-functions": (DONE, "README Flow 3. Tested by the maintainer"),
    "features/3d-secure/3ds-implementations/3ds-responses": (REFERENCE, ""),
    "features/3d-secure/3ds-implementations/3ds-mpi-only-rest": (DONE, "Authentication-only flow"),
    "features/3d-secure/3ds-implementations/3ds-mpi-only-web-sdk": (BROWSER, ""),
    "features/authentication": (DONE, "`authentication.get_session_token`"),
    "features/financial-operations/auth-and-settle": (DONE, "`financial.settle_transaction`"),
    "features/financial-operations/currency-conversion-dcc-and-mcp/dynamic-currency-conversion-dcc"
    "/dcc-in-web-sdk-workflows": (BROWSER, ""),
    "features/financial-operations/payout": (DONE, "`financial.payout`, `financial.get_payout_status`"),
    "features/financial-operations/refund": (DONE, "`financial.refund_transaction`"),
    "features/financial-operations/void": (DONE, "`financial.void_transaction`"),
    "global-guides": (LOCAL_METHOD, ""),
    "home": (REFERENCE, ""),
    "integration": (REFERENCE, ""),
    "integration/payment-facilitators": (PLANNED, "Not reviewed yet"),
    "integration/response-handling": (PLANNED, "Error codes mapped to exceptions"),
    "integration/webhooks": (PLANNED, "Webhook verification"),
    "integration/webhooks/control-panel": (DONE, "`verify_event_webhook`. No real event received yet"),
    "integration/webhooks/payment-dmns": (DONE, "`verify_webhook`. Checked with real sandbox deliveries"),
    "integration/webhooks/withdrawal-dmns": (DONE, "`verify_withdrawal_webhook`"),
    "latin-america-guides": (LOCAL_METHOD, ""),
    "marketplaces-stub": (PLANNED, "Not reviewed yet"),
    "middle-east-africa-guides": (LOCAL_METHOD, ""),
    "online-payments": (REFERENCE, ""),
    "online-payments-docs": (REFERENCE, ""),
    "partner-tools": (REFERENCE, ""),
    "partner-tools-docs": (REFERENCE, ""),
    "partner-tools-docs/partner-features": (PLANNED, "Not reviewed yet"),
    "partner-tools-docs/partner-onboarding": (PARTNER, ""),
    "partner-tools-docs/reporting": (PARTNER, ""),
    "plugins": (PLUGIN, ""),
    "plugins-docs": (PLUGIN, ""),
    "security": (REFERENCE, ""),
    "security-docs": (REFERENCE, ""),
    "security-docs/risk-guide/chargebacks": (PLANNED, "Chargeback events and reason codes"),
    "us-and-canada-guides": (LOCAL_METHOD, ""),
    "us-and-canada-guides/playplus-guide-2/playplus-guide-web-sdk": (BROWSER, ""),
}


def implemented_endpoints() -> set[str]:
    source = "".join(path.read_text(encoding="utf-8") for path in (ROOT / "nuvei" / "services").glob("*.py"))
    return set(re.findall(r'Endpoint\("(?:withdrawal/)?(\w+)"', source))


def method_status(name: str, implemented: set[str]) -> tuple[str, str]:
    if name not in implemented:
        return METHOD_NOTES.get(name, (PLANNED, ""))
    return METHOD_NOTES.get(name, (DONE, ""))


def page_status(page: str) -> tuple[str, str]:
    # Published slugs sometimes carry a numeric suffix, e.g. payment-dmns_1321353.
    path = re.sub(r"_\d+$", "", page)
    matches = [prefix for prefix in PAGE_RULES if path == prefix or path.startswith(prefix + "/")]
    if not matches:
        raise SystemExit(f"No rule for documentation page: {page}")
    return PAGE_RULES[max(matches, key=len)]


def table(heading: str, rows: list[tuple[str, tuple[str, str]]]) -> list[str]:
    lines = ["| " + heading + " | Status | Note |", "|---|---|---|"]
    return lines + [f"| {label} | {status} | {note} |" for label, (status, note) in rows]


def render() -> str:
    rest1 = json.loads((HERE / "rest1.json").read_text(encoding="utf-8"))
    operations = (HERE / "rest2.txt").read_text(encoding="utf-8").split()
    pages = (HERE / "pages.txt").read_text(encoding="utf-8").split()
    implemented = implemented_endpoints()

    server = [
        (f"[`{path}`]({DOCS}/api/{reference}#{name})", method_status(name, implemented))
        for key, reference in REFERENCES.items()
        for name, path in rest1[key]
    ]
    documented = {name for key in REFERENCES for name, _ in rest1[key]}
    unlisted = [(f"`{name}`", UNLISTED_NOTES[name]) for name in implemented - documented]
    browser = [(f"`{name}`", (BROWSER, "")) for name in rest1["browser"]]
    rest2 = [(f"[`{op}`]({DOCS}/api/v2/main/docs/{op})", (PLANNED, "")) for op in operations]
    guides = [(f"[{page}]({DOCS}/documentation/{page}/)", page_status(page)) for page in pages]

    sections = [
        ("REST 1.0 methods", "Method", server),
        ("REST 2.0 operations", "Operation", rest2),
        ("Guides", "Page", guides),
        ("Methods in the SDK that Nuvei's reference no longer lists", "Method", sorted(unlisted)),
        ("Browser methods in the REST 1.0 reference", "Method", browser),
    ]

    lines = [
        "# Coverage of Nuvei's documentation",
        "",
        "<!-- Generated by tools/coverage/generate.py. Do not edit by hand. -->",
        "",
        f"Taken from Nuvei's sitemaps and API references on {rest1['fetched']}. "
        "Draft and retired pages (`_temp_`, `_legacy_`) and the French translation are left out.",
        "",
        "- **done**: implemented and tested offline. `tests/test_sandbox.py` also runs the main REST 1.0 card flows "
        "against Nuvei's sandbox.",
        "- **planned**: missing, incomplete, or not reviewed yet.",
        "- **out of scope**: not something a server-side Python SDK can cover, with the reason.",
        "",
        "| Section | Done | Planned | Out of scope |",
        "|---|---|---|---|",
    ]
    for title, _, rows in sections:
        counts = Counter(status.split(":")[0] for _, (status, _) in rows)
        lines.append(f"| {title} | {counts['done']} | {counts['planned']} | {counts['out of scope']} |")
    for title, heading, rows in sections:
        lines += ["", f"## {title}", "", *table(heading, rows)]
    return "\n".join(lines) + "\n"


def main() -> None:
    content = render()
    if "--check" not in sys.argv[1:]:
        OUTPUT.write_text(content, encoding="utf-8")
    elif not OUTPUT.exists() or OUTPUT.read_text(encoding="utf-8") != content:
        raise SystemExit("docs/coverage.md is out of date. Run: python tools/coverage/generate.py")


if __name__ == "__main__":
    main()
