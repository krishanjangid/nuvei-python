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
UNVERIFIED = "unverified"
BROWSER = "out of scope: browser or mobile SDK"
PLUGIN = "out of scope: e-commerce plugin"
PANEL = "out of scope: Control Panel screen with no API"
REFERENCE = "out of scope: overview or reference text with nothing to implement"
SETUP = "out of scope: manual account or device setup"
PARTNER = "out of scope: a separate Nuvei API for partners and reporting"
LOCAL_METHOD = "out of scope: guide to local payment methods, not reviewed"

UNLISTED_NOTES = {
    "getOrderDetails": (DONE, ""),
    "paymentCC": (DONE, "Still served in the sandbox; no payment was made with it"),
    "paymentAPM": (DONE, "Still served in the sandbox; no payment was made with it"),
    "dynamic3D": (DONE, "Still served in the sandbox; no payment was made with it"),
    "getSubscriptionPlans": (DONE, "Deprecated: the sandbox answers HTTP 404"),
    "getClientInfo": (DONE, "Only in the Paze guide. The sandbox answers it"),
}

# How Nuvei's documentation names the REST 2.0 groups that nuvei.v2 names differently.
REST2_GROUPS = {"apple_pay": "applepay", "google_pay": "googlepay", "orders": "order", "payments": "payment"}

REST2_NOTES = {
    "order/get-orders-status": (UNVERIFIED, "`orders.get_status`"),
    "order/patch-order": (UNVERIFIED, "`orders.update`"),
}

# The longest matching prefix decides. A page that matches nothing is an error.
PAGE_RULES: dict[str, tuple[str, str]] = {
    "accept-payment": (REFERENCE, ""),
    "accept-payment/mobile-sdk": (BROWSER, ""),
    "accept-payment/payment-page": (DONE, "`payment_page`; the return URL with `verify_webhook`"),
    "accept-payment/payment-page/cashier/cashier-events-guide": (BROWSER, ""),
    "accept-payment/payment-page/cashier/withdrawal-guide": (DONE, "`withdrawal_page`"),
    "accept-payment/payment-page/cashier-demo-sites": (REFERENCE, ""),
    "accept-payment/self-track": (SETUP, ""),
    "accept-payment/server-to-server": (REFERENCE, ""),
    "accept-payment/server-to-server/rest-1-0": (
        DONE,
        "3D Secure and plain payment flows. 3D Secure tested by the maintainer",
    ),
    "accept-payment/simply-connect": (BROWSER, ""),
    "accept-payment/web-sdk": (BROWSER, ""),
    "additional-links": (REFERENCE, ""),
    "additional-links/rest-2-0": (REFERENCE, ""),
    "additional-links/rest-2-0/api-reference-2": (DONE, "`nuvei.v2`"),
    "additional-links/rest-2-0/apms": (REFERENCE, ""),
    "additional-links/rest-2-0/apms/ach": (UNVERIFIED, "`payments.create`"),
    "additional-links/rest-2-0/apms/apm-input-parameters": (UNVERIFIED, "`alternativePaymentMethod`"),
    "additional-links/rest-2-0/apms/digital-wallets": (REFERENCE, ""),
    "additional-links/rest-2-0/apms/digital-wallets/paze-2": (REFERENCE, ""),
    "additional-links/rest-2-0/apms/paypal": (DONE, "`payments.create` and `payments.payout`"),
    "additional-links/rest-2-0/apms/skrill-2": (UNVERIFIED, "`payments.create` and `payments.payout`"),
    "additional-links/rest-2-0/apms/sofort": (DONE, "`payments.create` and `payments.payout`"),
    "additional-links/rest-2-0/features": (REFERENCE, ""),
    "additional-links/rest-2-0/features/buyer-management": (UNVERIFIED, "`accounts`"),
    "additional-links/rest-2-0/features/card-flows-operations": (REFERENCE, ""),
    "additional-links/rest-2-0/features/card-flows-operations/3d-secure": (
        DONE,
        "`payments.create`, `submit_fingerprint`, `submit_challenge`",
    ),
    "additional-links/rest-2-0/features/card-flows-operations/card-on-file": (DONE, "`paymentOption.store`"),
    "additional-links/rest-2-0/features/card-flows-operations/cardholder-name-verification-ani": (
        DONE,
        "`nameVerification` in `payments.create`",
    ),
    "additional-links/rest-2-0/features/card-flows-operations/merchant-initiated-transactions": (
        DONE,
        "`rebill` in `payments.create`",
    ),
    "additional-links/rest-2-0/features/card-flows-operations/zero-authorization": (
        UNVERIFIED,
        "`zeroAmountReason` in `payments.create`",
    ),
    "additional-links/rest-2-0/features/financial-operations": (REFERENCE, ""),
    "additional-links/rest-2-0/features/financial-operations/account-funding-transactions": (
        UNVERIFIED,
        "`recipientDetails` in `payments.create`",
    ),
    "additional-links/rest-2-0/features/financial-operations/currency-conversion": (
        DONE,
        "`currency.get_rates`, `currencyConversion`",
    ),
    "additional-links/rest-2-0/features/financial-operations/payout": (UNVERIFIED, "`payments.payout`"),
    "additional-links/rest-2-0/features/payment-tokens": (UNVERIFIED, "`accounts`"),
    "additional-links/rest-2-0/features/retrieving-pix-balances": (DONE, "`balances.get_balances`"),
    "additional-links/rest-2-0/integration": (REFERENCE, ""),
    "additional-links/rest-2-0/network-token-processing": (
        UNVERIFIED,
        "`networkToken` in `payments.create` and `payments.payout`",
    ),
    "additional-links/rest-2-0/apms/digital-wallets/apple-pay": (DONE, "`networkToken` in `payments.create`"),
    "additional-links/rest-2-0/apms/digital-wallets/apple-pay/domain-registration-for-apple-pay": (
        DONE,
        "`apple_pay.register_domains`",
    ),
    "additional-links/rest-2-0/apms/digital-wallets/google-pay": (DONE, "`networkToken` in `payments.create`"),
    "additional-links/rest-2-0/apms/digital-wallets/google-pay/domain-registration": (
        DONE,
        "`google_pay.register_domains`",
    ),
    "additional-links/rest-2-0/features/authentication": (DONE, "`api_key`"),
    "additional-links/rest-2-0/features/card-flows-operations/non-3d-secure": (DONE, "`payments.create`"),
    "additional-links/rest-2-0/features/dispute-management": (UNVERIFIED, "`v2` `disputes` and `parse_dispute_event`"),
    "additional-links/rest-2-0/features/financial-operations/auth-and-settle": (DONE, "`payments.settle`"),
    "additional-links/rest-2-0/features/financial-operations/refund": (DONE, "`payments.refund` and `refund_settle`"),
    "additional-links/rest-2-0/features/financial-operations/void": (DONE, "`payments.void` and the `void_` methods"),
    "additional-links/rest-2-0/features/idempotency-support": (DONE, "`idempotency_key`"),
    "additional-links/rest-2-0/features/tokenization-in-rest-2-0-payments": (DONE, "`paymentOption.store`"),
    "additional-links/rest-2-0/integration/response-handling": (UNVERIFIED, "`v2.get_status` and exceptions"),
    "additional-links/rest-2-0/integration/webhooks": (UNVERIFIED, "`v2.verify_webhook`. Beta"),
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
    "digital-wallets": (REFERENCE, ""),
    "digital-wallets/click-to-pay": (UNVERIFIED, "`payments.init_payment`, or `v2` `payments.create`"),
    "digital-wallets/google-pay/domain-registration": (DONE, "`client.google_pay`"),
    "digital-wallets/paze": (DONE, "`paze.get_client_info`; the token in `payments.payment`"),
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
    "features": (REFERENCE, ""),
    "features/3d-secure": (REFERENCE, ""),
    "features/3d-secure/3ds-data-only-risk-data-sharing": (DONE, "Extra fields in `payment` and `open_order`"),
    "features/3d-secure/3ds-implementations/3d-secure-requestor-initiated-authentication-3ri": (
        DONE,
        "`externalSchemeDetails` in `payments.payment`",
    ),
    "features/3d-secure/3ds-implementations/3ds-external-mpi": (DONE, "`externalMpi` in `payments.payment`"),
    "features/3d-secure/3ds-explained": (REFERENCE, ""),
    "features/3d-secure/3ds-functions": (DONE, "README Flow 3. Tested by the maintainer"),
    "features/3d-secure/3ds-implementations/3ds-responses": (REFERENCE, ""),
    "features/3d-secure/3ds-implementations/3ds-mpi-only-rest": (DONE, "Authentication-only flow"),
    "features/3d-secure/3ds-implementations/3ds-mpi-only-web-sdk": (BROWSER, ""),
    "features/addendums/airline": (DONE, "`addendums` in `payments.payment`"),
    "features/addendums/level-2-3": (DONE, "`addendums` in `financial.settle_transaction`"),
    "features/addendums/local-payment-installments": (DONE, "`addendums` in `payment` and `open_order`"),
    "features/addendums/lodging": (DONE, "`addendums` in `financial.settle_transaction`"),
    "features/addendums/marketplace": (DONE, "`addendums` in `payments.payment`"),
    "features/authentication": (DONE, "`authentication.get_session_token`"),
    "features/card-operations/bancontact/bancontact-manual": (DONE, "`payments.payment`"),
    "features/card-operations/blocking-cards": (BROWSER, ""),
    "features/card-operations/card-on-file": (DONE, "`storedCredentials` in `payments.payment`"),
    "features/card-operations/cardholder-name-verification": (DONE, "`cardHolderNameVerification`"),
    "features/card-operations/merchant-initiated-transactions": (DONE, "`isRebilling` and `rebillingType`"),
    "features/card-operations/zero-authorization": (DONE, "`amount=\"0\"` with `transactionType=\"Auth\"`"),
    "features/co-badged-cards": (DONE, "`payments` and `financial.payout`"),
    "features/financial-operations/aft": (DONE, "`recipientDetails` in `payments.payment`"),
    "features/financial-operations/auth-and-settle": (DONE, "`financial.settle_transaction`"),
    "features/financial-operations/currency-conversion-dcc-and-mcp/dynamic-currency-conversion-dcc"
    "/dcc-in-web-sdk-workflows": (BROWSER, ""),
    "features/financial-operations/currency-conversion-dcc-and-mcp/dynamic-currency-conversion-dcc"
    "/dcc-in-rest-api-workflows": (DONE, "`payments.get_dcc_details`, `currencyConversion`"),
    "features/financial-operations/currency-conversion-dcc-and-mcp/multiple-currency-pricing-mcp": (
        DONE,
        "`payments.get_mcp_rates`, `currencyConversion`",
    ),
    "features/financial-operations/p2p": (DONE, "`payments.p2p_payment`"),
    "features/financial-operations/partial-approval": (DONE, "`isPartialApproval`"),
    "features/financial-operations/payout": (DONE, "`financial.payout`, `financial.get_payout_status`"),
    "features/financial-operations/pre-chargeback": (
        UNVERIFIED,
        "`parse_dispute_event`, `disputes.pre_dispute_decision`",
    ),
    "features/financial-operations/refund": (DONE, "`financial.refund_transaction`"),
    "features/financial-operations/void": (DONE, "`financial.void_transaction`"),
    "features/network-tokenization": (DONE, "`payments` and `financial.payout`"),
    "features/subscription-rebilling": (UNVERIFIED, "`subscriptions`, `verify_subscription_webhook`"),
    "global-guides": (LOCAL_METHOD, ""),
    "home": (REFERENCE, ""),
    "integration": (REFERENCE, ""),
    "integration/payment-facilitators": (DONE, "`subMerchant` in `payments.payment`. Onboarding is a separate API"),
    "integration/response-handling": (DONE, "Exceptions, `is_approved`"),
    "integration/webhooks": (DONE, "`verify_webhook` and the other verifiers"),
    "integration/webhooks/control-panel": (UNVERIFIED, "`verify_event_webhook`, `parse_dispute_event`"),
    "integration/webhooks/payment-dmns": (DONE, "`verify_webhook`. Checked with real sandbox deliveries"),
    "integration/webhooks/withdrawal-dmns": (UNVERIFIED, "`verify_withdrawal_webhook`"),
    "latin-america-guides": (LOCAL_METHOD, ""),
    "marketplaces-stub": (PARTNER, ""),
    "marketplaces-stub/integration-of-visa-reporting-for-marketplaces": (DONE, "`items` in the request"),
    "middle-east-africa-guides": (LOCAL_METHOD, ""),
    "online-payments": (REFERENCE, ""),
    "online-payments-docs": (REFERENCE, ""),
    "partner-tools": (REFERENCE, ""),
    "partner-tools-docs": (REFERENCE, ""),
    "partner-tools-docs/partner-features": (REFERENCE, ""),
    "partner-tools-docs/partner-features/dynamic-merchant-category-code": (DONE, "`mcc` in the request"),
    "partner-tools-docs/partner-onboarding": (PARTNER, ""),
    "partner-tools-docs/reporting": (PARTNER, ""),
    "plugins": (PLUGIN, ""),
    "plugins-docs": (PLUGIN, ""),
    "security": (REFERENCE, ""),
    "security-docs": (REFERENCE, ""),
    "security-docs/risk-guide/chargebacks": (DONE, "`nuvei.disputes`"),
    "us-and-canada-guides": (LOCAL_METHOD, ""),
    "us-and-canada-guides/playplus-guide-2/playplus-guide-web-sdk": (BROWSER, ""),
}


def implemented_endpoints() -> set[str]:
    source = "".join(path.read_text(encoding="utf-8") for path in (ROOT / "nuvei" / "services").glob("*.py"))
    return set(re.findall(r'Endpoint\("(?:withdrawal/)?(\w+)"', source))


def implemented_operations() -> set[str]:
    operations = set()
    for path in (ROOT / "nuvei" / "v2" / "services").glob("*.py"):
        group = REST2_GROUPS.get(path.stem, path.stem)
        for name in re.findall(r'Endpoint\(\s*"(\w+)"', path.read_text(encoding="utf-8")):
            operations.add(f"{group}/{re.sub(r'(?=[A-Z])', '-', name).lower()}")
    return operations


def method_status(name: str, implemented: set[str]) -> tuple[str, str]:
    return (DONE if name in implemented else PLANNED), ""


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
    implemented2 = implemented_operations()
    rest2 = [
        (f"[`{op}`]({DOCS}/api/v2/main/docs/{op})", REST2_NOTES.get(op, (DONE if op in implemented2 else PLANNED, "")))
        for op in operations
    ]
    guides = [(f"[{page}]({DOCS}/documentation/{page}/)", page_status(page)) for page in pages]

    sections = [
        ("REST 1.0 methods", "Method", server),
        ("REST 2.0 operations", "Operation", rest2),
        ("Guides", "Page", guides),
        ("Methods in the SDK that Nuvei's reference does not list", "Method", sorted(unlisted)),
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
        "against Nuvei's sandbox. REST 2.0 support is a beta version.",
        "- **unverified**: implemented as documented and tested offline, with a point only the real service can "
        "confirm. See [open questions](rest2-open-questions.md).",
        "- **planned**: missing, incomplete, or not reviewed yet.",
        "- **out of scope**: not something a server-side Python SDK can cover, with the reason.",
        "",
        "| Section | Done | Unverified | Planned | Out of scope |",
        "|---|---|---|---|---|",
    ]
    for title, _, rows in sections:
        counts = Counter(status.split(":")[0] for _, (status, _) in rows)
        cells = [title, *(str(counts[status]) for status in (DONE, UNVERIFIED, PLANNED, "out of scope"))]
        lines.append(f"| {' | '.join(cells)} |")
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
