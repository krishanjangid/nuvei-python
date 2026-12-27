# Nuvei Python SDK

[![Downloads](https://static.pepy.tech/personalized-badge/nuvei?period=total&units=international_system&left_color=grey&right_color=orange&left_text=Downloads)](https://pepy.tech/project/nuvei)
[![pypi](https://img.shields.io/pypi/v/nuvei?label=latest%20version)](https://pypi.org/project/nuvei/)
[![Python](https://img.shields.io/pypi/pyversions/nuvei)](https://pypi.org/project/nuvei/)
[![CI](https://img.shields.io/github/actions/workflow/status/krishanjangid/nuvei-python/ci.yml?label=CI)](https://github.com/krishanjangid/nuvei-python/actions/workflows/ci.yml)
[![Issues](https://img.shields.io/github/issues-raw/krishanjangid/nuvei-python)](https://github.com/krishanjangid/nuvei-python/issues)
[![Contributors](https://img.shields.io/github/contributors/krishanjangid/nuvei-python)](https://github.com/krishanjangid/nuvei-python/graphs/contributors)
[![License](https://img.shields.io/pypi/l/nuvei)](https://github.com/krishanjangid/nuvei-python/blob/main/LICENSE)
[![GitHub Follows](https://img.shields.io/github/followers/krishanjangid?label=Github%20Follows)](https://github.com/krishanjangid)

An unofficial Python SDK for the **Nuvei REST API v1.0** and **v2.0 (Beta)** — payments, 3D Secure, Apple Pay and Google Pay, refunds, payouts, withdrawals, subscriptions, saved payment methods and webhooks, all in one package.

> This is a community project. It is not made, endorsed or supported by Nuvei. For problems with this package, [open an issue](https://github.com/krishanjangid/nuvei-python/issues). For questions about your Nuvei account, contact Nuvei.

**Requires Python 3.9+**

---

### Quick Links

- [Features](#features) · [Installation](#installation) · [Which API?](#which-api-should-i-use) · [Quick Start](#quick-start) · [Service Modules](#service-modules)
- [Integration Flows](#integration-flows) · [Webhook Verification](#webhook-dmn-verification) · [Configuration](#configuration)
- [Error Handling](#error-handling) · [Testing & Development](#testing--development) · [Helpful Resources](#helpful-resources)
- [Contributing](#contributing) · [Changelog](#changelog) · [License](#license)

---

## Features

- **REST API v1.0** — authentication, payments, financial operations, 3D Secure, card operations, subscriptions, user & UPO management, advanced APM, withdrawals, and links to Nuvei's hosted payment page. See [Service Modules](#service-modules)
- **REST API v2.0 (Beta)** — a separate client in `nuvei.v2` with all 49 published operations. See [REST 2.0](#rest-20-beta)
- **Sync and async clients** — powered by `httpx`
- **Automatic checksum calculation** — SHA-256 (default) or MD5
- **Webhook/DMN verification** — validate `advanceResponseChecksum` on incoming notifications
- **Type-annotated** — request and response types for both APIs, with a `py.typed` marker (PEP 561). See [Types](#types)
- **Minimal dependencies** — only `httpx`

## Installation

```bash
pip install nuvei
```

Or for development:

```bash
pip install -e ".[dev]"
```

## Which API Should I Use?

| | REST 1.0 | REST 2.0 (Beta) |
|---|---|---|
| Client | `Nuvei`, `AsyncNuvei` | `NuveiV2`, `AsyncNuveiV2` from `nuvei.v2` |
| You need | Merchant ID, site ID and secret key | API key |
| Changes | Breaking changes only in a major version | Can change in a minor version |
| Use it for | Production | Trying REST 2.0 early |

**Use REST 1.0 for live payments** unless you have a reason to choose REST 2.0, which Nuvei still labels Beta.

This package supports both. If Nuvei deprecates REST 1.0, the client will keep working with a `DeprecationWarning`, and it will only be removed in a major version, once Nuvei has announced a shutdown date.

> Version 2.0.0 of this package is not Nuvei's REST 2.0. It will still support REST 1.0. Fix any `DeprecationWarning` you see before upgrading to it.

## Quick Start

### Synchronous Usage

```python
from nuvei import Nuvei

client = Nuvei(
    merchant_id="your_merchant_id",
    merchant_site_id="your_site_id",
    merchant_secret_key="your_secret_key",
    environment="test",  # or "prod"
)

# 1. Get a session token
session = client.get_session_token()
token = session["sessionToken"]

# 2. Open an order
order = client.open_order(amount="10.00", currency="USD")
order_token = order["sessionToken"]

# 3. Process a payment
result = client.payments.payment(
    sessionToken=order_token,
    amount="10.00",
    currency="USD",
    paymentOption={
        "card": {
            "cardNumber": "4111111111111111",
            "cardHolderName": "John Doe",
            "expirationMonth": "12",
            "expirationYear": "2028",
            "CVV": "217",
        }
    },
)
print(result["transactionId"], result["status"])
```

### Async Usage

```python
import asyncio
from nuvei import AsyncNuvei

async def main():
    async with AsyncNuvei(
        merchant_id="your_merchant_id",
        merchant_site_id="your_site_id",
        merchant_secret_key="your_secret_key",
        environment="test",
    ) as client:
        session = await client.get_session_token()
        print(session["sessionToken"])

asyncio.run(main())
```

### Examples

- [`examples/`](https://github.com/krishanjangid/nuvei-python/tree/main/examples) has one short script per task.
- Complete apps with 3D Secure, webhooks and refunds: [Django](https://github.com/krishanjangid/nuvei-python-django-example), [FastAPI](https://github.com/krishanjangid/nuvei-python-fastapi-example) and [Flask](https://github.com/krishanjangid/nuvei-python-flask-example).

## Service Modules

Access API endpoints through organized service namespaces:

| Service | Accessor | Endpoints |
|---------|----------|-----------|
| **Authentication** | `client.authentication` | `get_session_token` |
| **Orders** | `client.orders` | `open_order`, `update_order`, `get_order_details` |
| **Payments** | `client.payments` | `payment`, `payment_cc`, `payment_apm`, `init_payment`, `get_payment_status`, `get_transaction_details`, `p2p_payment`, `account_capture`, `get_mcp_rates`, `get_dcc_details` |
| **Financial** | `client.financial` | `settle_transaction`, `refund_transaction`, `void_transaction`, `payout`, `get_payout_status` |
| **3D Secure** | `client.three_d_secure` | `authorize3d`, `verify3d`, `dynamic3d` |
| **Card Operations** | `client.card_operations` | `card_tokenization`, `get_card_details` |
| **Users** | `client.users` | `create_user`, `update_user`, `get_user_details` |
| **UPOs** | `client.user_payment_options` | `add_upo_credit_card`, `add_upo_credit_card_by_temp_token`, `add_upo_credit_card_by_token`, `add_upo_apm`, `edit_upo_cc`, `edit_upo_apm`, `get_user_upos`, `delete_upo`, `suspend_upo`, `enable_upo`, `get_merchant_payment_methods` |
| **Subscriptions** | `client.subscriptions` | `create_plan`, `edit_plan`, `get_plans_list`, `create_subscription`, `edit_subscription`, `cancel_subscription`, `get_subscriptions_list`, `get_subscription_plans` |
| **Advanced APM** | `client.advanced_apm` | `add_bank_account`, `enroll_account`, `fund_account`, `get_account_details`, `get_document_url` |
| **Google Pay** | `client.google_pay` | `register_domains`, `unregister_domains`, `get_registered_domains`, `get_merchant_info` |
| **Paze** | `client.paze` | `get_client_info` |
| **Disputes** | `client.disputes` | `pre_dispute_decision` |
| **Withdrawals** | `client.withdrawals` | `submit_request`, `approve_request`, `cancel_request`, `decline_request`, `seal_request`, `get_requests`, `get_candidates_for_refund`, `place_order`, `settle_order`, `settle_orders`, `delete_order`, `update_orders`, `get_orders`, `get_order_ids`, `get_net_deposits`, `get_payment_method_net_deposits`, `update_net_deposit` |

### Not Covered Yet

The main gap is below. [docs/coverage.md](https://github.com/krishanjangid/nuvei-python/blob/main/docs/coverage.md) lists every method and page in Nuvei's documentation with its status.

- The REST 2.0 `/network-tokens` calls and `GET /buyers`, which are missing from Nuvei's published specification

`payment_cc`, `payment_apm`, `dynamic3d` and `get_order_details` call endpoints that Nuvei's current reference no longer lists. The sandbox still serves them. It no longer serves `get_subscription_plans`, which is deprecated; use `get_plans_list`.

---

## Integration Flows

### Flow 1: Simple Payment (Sale)

The most common flow — charge a customer immediately.

```python
from nuvei import Nuvei

client = Nuvei(
    merchant_id="...", merchant_site_id="...",
    merchant_secret_key="...", environment="test",
)

# Step 1: Open an order
order = client.open_order(amount="29.99", currency="USD")

# Step 2: Process the payment
result = client.payments.payment(
    sessionToken=order["sessionToken"],
    amount="29.99",
    currency="USD",
    transactionType="Sale",
    paymentOption={
        "card": {
            "cardNumber": "4111111111111111",
            "cardHolderName": "Jane Smith",
            "expirationMonth": "12",
            "expirationYear": "2028",
            "CVV": "217",
        }
    },
    deviceDetails={"ipAddress": "192.168.1.1"},
)

if result["status"] == "SUCCESS" and result["transactionStatus"] == "APPROVED":
    print(f"Payment approved! Transaction ID: {result['transactionId']}")
```

### Flow 2: Auth and Settle

Authorize first, then settle (capture) later — common for e-commerce.

```python
# Step 1: Open order
order = client.open_order(amount="100.00", currency="USD")

# Step 2: Authorize (hold funds, don't charge yet)
auth = client.payments.payment(
    sessionToken=order["sessionToken"],
    amount="100.00",
    currency="USD",
    transactionType="Auth",
    paymentOption={
        "card": {
            "cardNumber": "4111111111111111",
            "cardHolderName": "John Doe",
            "expirationMonth": "12",
            "expirationYear": "2028",
            "CVV": "217",
        }
    },
)

# Step 3: Settle (capture) — can be full or partial amount
settle = client.financial.settle_transaction(
    relatedTransactionId=auth["transactionId"],
    amount="100.00",  # or a partial amount like "50.00"
    currency="USD",
    authCode=auth["authCode"],
)
```

### Flow 3: Payment with 3D Secure

Nuvei documents two separate 3D Secure flows. Use the payment flow unless you only need the authentication result.

**Payment flow** ([Nuvei guide](https://docs.nuvei.com/documentation/accept-payment/server-to-server/rest-1-0)): `/payment` runs the authentication. If the issuer asks for a challenge, you send a second `/payment` after it.

```python
card = {
    "cardNumber": "4000027891380961",  # test card that triggers a challenge
    "cardHolderName": "CL-BRW1",
    "expirationMonth": "12",
    "expirationYear": "2030",
    "CVV": "217",
}
order = {
    "sessionToken": client.get_session_token()["sessionToken"],
    "amount": "200.00",
    "currency": "USD",
    "billingAddress": {
        "firstName": "John", "lastName": "Smith", "country": "US", "email": "john@example.com",
    },
    "deviceDetails": {"ipAddress": "203.0.113.10"},
}

# Step 1: Check whether the card supports 3DS
init = client.payments.init_payment(
    sessionToken=order["sessionToken"],
    amount=order["amount"],
    currency=order["currency"],
    deviceDetails=order["deviceDetails"],
    paymentOption={
        "card": {**card, "threeD": {"methodNotificationUrl": "https://your-site.com/3ds-method"}},
    },
)
init_three_d = init["paymentOption"]["card"]["threeD"]
# If init_three_d["v2supported"] is "false", send the payment without a threeD block.

# Step 2: If init_three_d has a methodUrl, load it in a hidden iframe (fingerprinting)

# Step 3: Send the payment with the threeD block
three_d = {
    "methodCompletionInd": "U",  # "Y" or "N" if you ran fingerprinting
    "version": init_three_d["version"],
    "notificationURL": "https://your-site.com/3ds-challenge",
    "merchantURL": "https://your-site.com",
    "platformType": "02",
    "v2AdditionalParams": {"challengeWindowSize": "05"},
    "browserDetails": {  # collect these from the customer's browser
        "acceptHeader": "text/html,application/xhtml+xml",
        "ip": "203.0.113.10",
        "javaEnabled": "TRUE",
        "javaScriptEnabled": "TRUE",
        "language": "EN",
        "colorDepth": "48",
        "screenHeight": "400",
        "screenWidth": "600",
        "timeZone": "0",
        "userAgent": "Mozilla/5.0",
    },
}
payment = client.payments.payment(
    **order,
    transactionType="Sale",
    relatedTransactionId=init["transactionId"],
    paymentOption={"card": {**card, "threeD": three_d}},
)

# Step 4: On REDIRECT, send the customer to the challenge at threeD["acsUrl"] with threeD["cReq"].
# When it succeeds, complete the payment without the threeD block.
if payment["transactionStatus"] == "REDIRECT":
    payment = client.payments.payment(
        **order,
        transactionType="Sale",
        relatedTransactionId=payment["transactionId"],
        paymentOption={"card": card},
    )
```

**Authentication-only flow** ([Nuvei guide](https://docs.nuvei.com/documentation/features/3d-secure/3ds-implementations/3ds-mpi-only-rest)): use this to get the `eci` and `cavv` values and pay through another provider. Steps 1 and 2 are the same as above.

```python
auth = client.three_d_secure.authorize3d(
    **order,
    relatedTransactionId=init["transactionId"],
    paymentOption={"card": {**card, "threeD": three_d}},
)

# On REDIRECT, run the challenge. When it succeeds, fetch the result.
if auth["transactionStatus"] == "REDIRECT":
    auth = client.three_d_secure.verify3d(
        **order,
        relatedTransactionId=auth["transactionId"],
        paymentOption={"card": card},
    )

result = auth["paymentOption"]["card"]["threeD"]
print(result["eci"], result["cavv"])
```

### Flow 4: Returning Customer (CIT / MIT with UPO)

Save a payment method after the first transaction, then use it for future payments.

```python
# --- First-time payment: Customer-Initiated Transaction (CIT) ---

# Step 1: Create the user
client.users.create_user(
    userTokenId="customer_12345",
    countryCode="US",
    firstName="Jane",
    lastName="Smith",
    email="jane@example.com",
)

# Step 2: Open order with userTokenId
order = client.open_order(
    amount="49.99", currency="USD",
    userTokenId="customer_12345",
)

# Step 3: Process first payment (card is saved automatically with userTokenId)
first_payment = client.payments.payment(
    sessionToken=order["sessionToken"],
    amount="49.99",
    currency="USD",
    transactionType="Sale",
    userTokenId="customer_12345",
    paymentOption={
        "card": {
            "cardNumber": "4111111111111111",
            "cardHolderName": "Jane Smith",
            "expirationMonth": "12",
            "expirationYear": "2028",
            "CVV": "217",
        }
    },
)

# Step 4: Get saved payment methods (UPOs)
upos = client.user_payment_options.get_user_upos(
    userTokenId="customer_12345",
)
upo_id = upos["paymentMethods"][0]["userPaymentOptionId"]

# --- Future payment: Use saved UPO (CIT or MIT) ---

order2 = client.open_order(
    amount="49.99", currency="USD",
    userTokenId="customer_12345",
)

future_payment = client.payments.payment(
    sessionToken=order2["sessionToken"],
    amount="49.99",
    currency="USD",
    transactionType="Sale",
    userTokenId="customer_12345",
    paymentOption={"userPaymentOptionId": upo_id},
    isRebilling="0",  # "1" for MIT (merchant-initiated)
)
```

### Flow 5: Subscription / Rebilling

Set up automatic recurring payments.

```python
# Step 1: Create a plan
plan = client.subscriptions.create_plan(
    name="Premium Monthly",
    initialAmount="0.00",
    recurringAmount="29.99",
    currency="USD",
    endAfter={"day": "0", "month": "12", "year": "0"},
    startAfter={"day": "0", "month": "1", "year": "0"},
)

# Step 2: Create a subscription for the user
sub = client.subscriptions.create_subscription(
    userTokenId="customer_12345",
    planId=plan["planId"],
    userPaymentOptionId=upo_id,
    initialAmount="0.00",
    recurringAmount="29.99",
    currency="USD",
    endAfter={"day": "0", "month": "12", "year": "0"},
)

# Step 3: List the user's subscriptions
subs = client.subscriptions.get_subscriptions_list(
    userTokenId="customer_12345",
)

# Step 4: Cancel when needed
client.subscriptions.cancel_subscription(
    subscriptionId=sub["subscriptionId"],
)
```

### Flow 6: Refund

```python
# Full refund
refund = client.financial.refund_transaction(
    relatedTransactionId="original_txn_id",
    amount="49.99",
    currency="USD",
    clientUniqueId="refund-001",
    authCode="original_auth_code",
)

# Partial refund
partial_refund = client.financial.refund_transaction(
    relatedTransactionId="original_txn_id",
    amount="10.00",  # partial amount
    currency="USD",
    clientUniqueId="refund-002",
    authCode="original_auth_code",
)
```

### Flow 7: Void

Cancel a transaction before settlement.

```python
void = client.financial.void_transaction(
    relatedTransactionId="original_txn_id",
    amount="49.99",
    currency="USD",
    authCode="original_auth_code",
)
```

### Flow 8: Payout

Send money to a payment method (credit/disbursement).

```python
payout = client.financial.payout(
    userTokenId="customer_12345",
    amount="100.00",
    currency="USD",
    userPaymentOption={"userPaymentOptionId": upo_id},
    comment="Withdrawal payout",
)

# Check payout status
status = client.financial.get_payout_status(
    clientRequestId=payout["clientRequestId"],
)
```

### Flow 9: Apple Pay and Google Pay

Send the encrypted token from the wallet in `externalToken`, in place of the card number.

```python
card = {
    "cardHolderName": "Jane Smith",
    "externalToken": {
        "externalTokenProvider": "GooglePay",  # or "ApplePay"
        "mobileToken": mobile_token,  # the string from your frontend
    },
}
order = {
    "sessionToken": session_token,
    "amount": "49.99",
    "currency": "USD",
    "clientUniqueId": "order-1001",
    "billingAddress": {"country": "US", "email": "jane@example.com"},
    "deviceDetails": {"ipAddress": "203.0.113.10"},
}
payment = client.payments.payment(**order, transactionType="Sale", paymentOption={"card": card})
```

- **Google Pay**: `mobileToken` is `JSON.stringify(paymentData.paymentMethodData)`. Send the whole object, not only the token inside it.
- **Apple Pay**: `mobileToken` is the token Nuvei's `sc_api_applepay.min.js` returns. Turn it into a JSON string if it arrives as an object.
- **Session token**: use one for all the calls of a payment. If Nuvei issued your Google Pay `merchantInfo`, use the session token it was issued for.
- **3D Secure**: Flow 3 works with this `card` too. Send `externalToken` again at every step.
- **Saving the card**: add `userTokenId`, and Nuvei returns a `userPaymentOptionId`.
- **Your own decryption**: send `cardNumber`, `expirationMonth`, `expirationYear`, `brand` and `last4Digits` in `card`, and put `cryptogram` and the optional `eciProvider` in `externalToken` instead of `mobileToken`. Apple Pay also needs `deviceDetails.deviceManufacturerIdentifier`.

Google Pay needs `merchantInfo` in its `PaymentDataRequest`. If you registered your domains with Nuvei, get it for each payment and send it to your frontend with the session token:

```python
session_token = client.get_session_token()["sessionToken"]
merchant_info = client.google_pay.get_merchant_info(
    merchantOrigin="shop.example.com",  # a registered domain, without https://
    sessionToken=session_token,
)["merchantInfo"]
```

Treat the token as card data: don't log or store it. Nuvei's guides: [Apple Pay](https://docs.nuvei.com/documentation/digital-wallets/apple-pay-guides/apple-pay-integrations/apple-pay-rest-api/), [Google Pay](https://docs.nuvei.com/documentation/digital-wallets/google-pay/google-pay-integration/google-pay-integration-3ds/).

### Flow 10: Withdrawals

For customers who ask to withdraw money and wait for your approval. To send money without that step, use Flow 8.

```python
request = client.withdrawals.submit_request(
    userTokenId="customer_12345",
    userPMId=upo_id,  # a saved userPaymentOptionId
    amount="25.00",
    currency="USD",
    merchantWDRequestId="withdrawal-1001",
    merchantUniqueId="withdrawal-1001",
)

# This pays the customer. To refuse, call decline_request with the same fields.
client.withdrawals.approve_request(
    wdRequestId=request["wdRequestId"],
    merchantWDRequestId="withdrawal-1001",
)
```

- **Two-step accounts**: Nuvei can set your account to "double message" mode. Approving then doesn't move the money until you call `settle_order`.
- **Splitting a payout**: call `place_order` for each payment method instead of `approve_request`, then `seal_request` if you paid out less than was asked.
- **Several orders at once**: `settle_orders` and `update_orders` succeed even for an order that doesn't exist. Check the result with `get_orders`.
- **Differences from Nuvei's reference**: its sandbox wants dates as `yyyyMMdd` or `yyyyMMddHHmm`, `currency` in lower case in the amount ranges, `from` and `to` in the other ranges, and `comment` in `settle_order`.

### Flow 11: Payment Page and Cashier

Nuvei hosts a page where the customer enters their card or picks another payment method. You only build a signed link to it. This makes no request, so don't `await` it on `AsyncNuvei`.

```python
page = client.payment_page(
    total_amount="25.00",
    currency="USD",
    user_token_id="customer_12345",
    item_name_1="Order 1001",
    item_amount_1="25.00",
    item_quantity_1="1",
    merchant_unique_id="order-1001",
    email="jane@example.com",
    country="US",
    success_url="https://example.com/success",
    notify_url="https://example.com/nuvei/webhook",
)

# Redirect the customer to page.url, or POST page.fields to page.action from a form.
```

For withdrawals, `client.withdrawal_page` does the same for a customer who already exists:

```python
page = client.withdrawal_page(
    user_token="auto",
    user_token_id="customer_12345",
    wd_amount="25.00",
    wd_currency="USD",
    wd_min_amount="10.00",
    wd_max_amount="100.00",
)
```

- **Field names** follow Nuvei's lists for the [payment page](https://docs.nuvei.com/documentation/accept-payment/payment-page/input-parameters/) and the [withdrawal page](https://docs.nuvei.com/documentation/accept-payment/payment-page/cashier/withdrawal-guide/), which differ from the rest of the API. You can pass any field in them.
- **Total**: `total_amount` must equal the items plus tax, shipping and handling, less discounts.
- **Callback URLs** set with `url_details` are used here too.
- **Result**: confirm payments with the webhook, not with the page the customer returns to. You can check the parameters of the return URL with `verify_webhook`.
- Nuvei asks for a form POST instead of a link for the Cashier in production.

### Partial Approval and Currency Conversion

With `isPartialApproval="1"` the bank can approve less than you asked for. The payment still counts as approved, so compare the amounts before you ship:

```python
from decimal import Decimal

partial = payment.get("partialApproval")
if partial and Decimal(partial["processedAmount"]) < Decimal(partial["requestedAmount"]):
    print("Only", partial["processedAmount"], partial["processedCurrency"], "was paid")
```

To cancel it, call `client.financial.void_transaction`.

To charge in the customer's currency, get a rate from `client.payments.get_mcp_rates` or `get_dcc_details`, then add `currencyConversion` to the payment:

```python
currencyConversion={"type": "DCC", "originalAmount": "15", "originalCurrency": "GBP"}  # or "MCP"
```

Both have to be turned on for your account by Nuvei.

### Additional Fields

Methods send every keyword argument you pass, so you can use any field in Nuvei's reference, including ones this README doesn't mention:

```python
client.payments.payment(
    ...,
    customData="campaign-42",
    dynamicDescriptor={"merchantName": "My Shop", "merchantPhone": "5551234567"},
)
```

The SDK doesn't check field names when it runs, so a misspelled one goes to Nuvei as it is. [Types](#types) can catch that earlier. It always calculates `checksum` itself. It fills in `merchantId`, `merchantSiteId`, `clientRequestId` and `timeStamp` unless you pass them.

### Types

`nuvei.types` has a `TypedDict` for each REST 1.0 request and response, named after the endpoint and with Nuvei's own field names. Your editor completes the fields, and mypy or Pyright finds a misspelled one before it reaches Nuvei:

```python
from typing import cast

from nuvei.types import PaymentRequest, PaymentResponse

request: PaymentRequest = {
    "sessionToken": session_token,
    "amount": "10.00",
    "currency": "USD",
    "paymentOption": {"card": {"ccTempToken": temporary_token, "cardHolderName": "Jane Smith"}},
}
payment = cast(PaymentResponse, client.payments.payment(**request))
print(payment["transactionId"])
```

The types are optional, and nothing is checked when your code runs. Methods still return a plain `dict[str, Any]`, so existing code doesn't change. Any field can be missing from an answer; use `.get()` for the ones you don't always receive. A field the types don't have yet can go next to them: `payment(**request, newField="x")`.

The older `/paymentCC`, `/paymentAPM`, `/dynamic3D`, `/getOrderDetails` and `/getSubscriptionPlans` have no types, because Nuvei's reference no longer describes them.

---

## REST 2.0 (Beta)

`nuvei.v2` is a separate client for Nuvei's REST 2.0 API.

> **Beta version**: Nuvei labels this API Beta, and so do we. `NuveiV2` and `AsyncNuveiV2` can change in a minor release. Try your flows in Nuvei's sandbox before going live.
>
> Found a problem? [Open an issue](https://github.com/krishanjangid/nuvei-python/issues/new) with the SDK version, the method you called and Nuvei's error code. Leave out API keys, card numbers and customer details.

```python
from decimal import Decimal
from nuvei.v2 import NuveiV2, is_approved

client = NuveiV2(api_key="your_api_key", environment="test")

payment = client.payments.create(
    {
        "processingEntityId": "your_entity_id",
        "amount": Decimal("49.99"),
        "currency": "USD",
        "transactionType": "Sale",
        "paymentOption": {
            "store": "none",
            "card": {
                "cardNumber": "4111111111111111",
                "cardHolderName": "Jane Smith",
                "expirationMonth": "12",
                "expirationYear": "30",
                "cvv": "217",
            }
        },
    },
    idempotency_key="order-1001",
)
if is_approved(payment):
    print("Payment ID:", payment["paymentId"])
```

`get_status(payment)` returns Nuvei's status, which says what to do next:

| Status | What to do |
|--------|------------|
| `approved` | Done |
| `authorizedOnly` | Approved. Call `payments.settle` to take the money |
| `declined` | `payment["result"]["errors"]` has the `code` and `reason` |
| `pending` | Wait for the webhook |
| `redirect` | Send the customer to `payment["redirectUrl"]` |
| `fingerprint` | Post `threeD["fingerprintPayload"]` to `threeD["fingerprintUrl"]` in the browser, then call `payments.submit_fingerprint` |
| `challenge` | Send the customer to `threeD["acsUrl"]` with `threeD["cReq"]`, then call `payments.submit_challenge` |
| `actionRequired` | See `payment["actionDetails"]`. Nuvei's guide doesn't explain this status |

`threeD` is in `payment["paymentOption"]["card"]`, or in `networkToken` for a wallet. A status of `error` raises an exception, as described below.

`AsyncNuveiV2` has the same methods, awaited. The groups are `payments`, `accounts`, `orders`, `data`, `disputes`, `currency`, `balances`, `apple_pay`, `google_pay`, `paypal` and `paze`. Request and response types are in `nuvei.v2.types`.

- **Authentication** — pass `api_key`, or `access_token` for a bearer token. REST 1.0 credentials don't work here: get the API key and entity ID from [REST 2.0 API Credentials](https://docs.nuvei.com/documentation/control-panel-docs/settings/rest-2-0-api-credentials/) in Nuvei's Control Panel. Nuvei accepts only an API key for balances and for updating or reading an order.
- **Amounts** — REST 2.0 sends amounts as JSON numbers. Pass `Decimal` or `int`; a `float` raises `ValidationError`. Amounts in responses are `Decimal` or `int`.
- **Idempotency** — payments, account captures and `orders.create` send an idempotency key, generated if you don't pass one. Nuvei returns the original response for the same key within fifteen minutes. After an `UnknownOutcomeError`, resend the same request with the key in `error.idempotency_key` inside that time.
- **Dates** — `data.get_transactions` needs full UTC times such as `"2026-12-01T00:00:00Z"`. Nuvei rejects a plain date.
- **Retries** — `max_retries` repeats lookups. It repeats a payment only when the connection failed before anything was sent.
- **Saved cards** — if you leave out `paymentOption.store`, Nuvei saves the card for the buyer and requires `buyerDetails.buyerId`. The example uses `"none"`, so nothing is saved.
- **Wallets** — send `{"store": "none", "networkToken": {"provider": "GooglePay", "token": token}}` as the `paymentOption`, or `"ApplePay"`. The token is a string.
- **Additional fields** — `extra_body={"paymentOption": {"card": {"newField": "x"}}}` adds fields the types don't have yet, at any depth. It can't replace a value you already set.
- **Callback URLs** — `NuveiV2(..., url_details={"webhookUrl": os.environ.get("NUVEI_WEBHOOK_URL")})` sends the URL with every request that takes `urlDetails`. The other fields are `successUrl`, `failureUrl`, `pendingUrl` and `returnToAppUrl`. `None` is skipped, and `urlDetails` in a request wins.
- **Approvals** — `is_approved` is also true for an approved `Auth`, which Nuvei reports as `authorizedOnly`. It still has to be settled.
- **Declines** — returned like any other response, even when Nuvei sends them with HTTP 500. Pass `raise_on_decline=True` to get `DeclinedError` instead.
- **Errors** — the same classes as REST 1.0. `error.code` holds Nuvei's code, such as `"5000.1001"`. `StillProcessingError`, a kind of `UnknownOutcomeError`, means Nuvei has not finished the request, so don't send it as a new payment.

### REST 2.0 Webhooks

These are signed differently from REST 1.0 ones, so use the function in `nuvei.v2`. Set `webhookUrl` on the client or in the payment to receive them.

```python
import json
from decimal import Decimal
from nuvei.v2 import get_status, verify_webhook

def handle_webhook(raw_body, headers):
    if not verify_webhook(raw_body, headers, secret="your_dmn_key"):
        return 401
    event = json.loads(raw_body, parse_float=Decimal)
    print(event["merchantTransactionId"], get_status(event))
    return 200
```

- Pass the raw body. The secret is the DMN key from [REST 2.0 API Credentials](https://docs.nuvei.com/documentation/control-panel-docs/settings/rest-2-0-api-credentials/), not the API key.
- A webhook more than 300 seconds old is refused. Change that with `tolerance`.
- For some payment methods a `pending` webhook is followed by a second one with the final status. The status can also be `updated`.
- To receive webhooks on your machine, open a tunnel with [Cloudflare Quick Tunnels](https://try.cloudflare.com/) (`cloudflared tunnel --url http://localhost:8000`) or [ngrok](https://ngrok.com/) (`ngrok http 8000`). Use its address, plus the path of your handler, as `webhookUrl`. Nuvei can't reach `localhost`. To test your handler without Nuvei, sign a webhook yourself with a made-up secret:

```python
import base64
import hashlib
import hmac
import time

body = b'{"merchantTransactionId": "order-1001", "result": {"status": "approved"}}'
timestamp = str(int(time.time()))
signed = hashlib.sha256(body).digest() + timestamp.encode()
digest = hmac.new(b"test_secret", signed, hashlib.sha256).digest()
headers = {
    "x-authentication-timestamp": timestamp,
    "x-authentication-digest": base64.b64encode(digest).decode(),
}
```

> **Beta**: Nuvei's [guide](https://docs.nuvei.com/documentation/additional-links/rest-2-0/integration/webhooks/) doesn't say whether the body hash is signed as bytes or as hex, so the function accepts both. If it refuses a genuine webhook, please [open an issue](https://github.com/krishanjangid/nuvei-python/issues/new).

## Webhook (DMN) Verification

Nuvei sends Direct Merchant Notifications (DMN) to your server after transaction events. Always verify the checksum. An empty secret key raises `ConfigurationError`, because anyone could sign for it.

```python
from nuvei import verify_webhook

# In your webhook handler (Flask, FastAPI, Django, etc.)
def handle_nuvei_webhook(params: dict):
    is_valid = verify_webhook(
        params,
        merchant_secret_key="your_secret_key",
        raise_on_failure=False,  # or True to raise ChecksumError
    )
    if is_valid:
        txn_id = params.get("PPP_TransactionID")
        status = params.get("Status")
        # Process the notification...
```

`params` can hold plain strings or the one-item lists `urllib.parse.parse_qs` returns. Nuvei also sends `PPP_TransactionID` as `PPP_TransactionId`, so look it up case-insensitively in your handler.

Control Panel events, such as chargebacks, are JSON and carry their checksum in a header. Verify the raw body before you parse it:

```python
from nuvei import verify_event_webhook

is_valid = verify_event_webhook(raw_body, headers.get("checksum"), merchant_secret_key="your_secret_key")
```

To read a verified dispute event, use `parse_dispute_event`: see [Disputes](#disputes).

`verify_webhook` was checked with real sandbox deliveries for a sale, an auth, a settle, a refund, a void and a decline. `verify_event_webhook` was checked with the example Nuvei publishes, not with a real event.

Withdrawal DMNs sign every field in the order sent, so pass the raw form body here too:

```python
from nuvei import verify_withdrawal_webhook

is_valid = verify_withdrawal_webhook(raw_body, merchant_secret_key="your_secret_key")
```

Nuvei can wait for your answer to a new request: `action=APPROVE`, `action=DECLINE` or `action=POSTPONE`. `APPROVE` pays the customer, so verify first. See Nuvei's [guide](https://docs.nuvei.com/documentation/integration/webhooks/withdrawal-dmns/).

Nuvei sets the address for these DMNs on your account, so ask its integration team to change it. A `notificationUrl` in the request is ignored, and so is the client's `url_details`.

Subscription DMNs, with a `dmnType` of `subscription` or `subscriptionPayment`, sign every value in order. Pass the raw form body:

```python
from nuvei import verify_subscription_webhook

is_valid = verify_subscription_webhook(raw_body, merchant_secret_key="your_secret_key")
```

This one follows Nuvei's [guide](https://docs.nuvei.com/documentation/features/subscription-rebilling/) and has not seen a real delivery yet.

For custom DMN types with different field orderings:

```python
from nuvei import verify_webhook_generic

verify_webhook_generic(
    params,
    merchant_secret_key="your_secret_key",
    checksum_fields=["fieldA", "fieldB", "fieldC"],
    checksum_param="advanceResponseChecksum",
    secret_position="prefix",  # or "suffix"
)
```

---

## Disputes

`nuvei.disputes` turns Nuvei's dispute events into typed objects and looks up reason codes. Turn the events on in the Control Panel, under Events Configuration.

```python
from nuvei import verify_event_webhook
from nuvei.disputes import AlertEvent, ChargebackEvent, ReasonCategory, parse_dispute_event

def handle_event(raw_body, headers):
    if not verify_event_webhook(raw_body, headers.get("checksum"), merchant_secret_key="your_secret_key"):
        return 401
    event = parse_dispute_event(raw_body)
    if isinstance(event, ChargebackEvent):
        print(event.transaction_id, event.amount, event.currency, event.status_category, event.due_date)
        if event.reason_code and event.reason_code.category is ReasonCategory.FRAUD:
            print("Fraud:", event.reason_code.description)
    elif isinstance(event, AlertEvent) and event.is_external:
        print("Answer within 48 hours:", event.ethoca_id)
    return 200
```

| Step | Event | What to do |
|------|-------|------------|
| 1. Alert, before a chargeback | `AlertEvent` | Payment made through Nuvei: answer in the Control Panel, or let an automatic refund rule do it. Made elsewhere (`is_external`): refund it there, then call `client.disputes.pre_dispute_decision` within 48 hours |
| 1. Visa RDR case | `RdrEvent` | Nothing. Your RDR rules already decided it |
| 2. Retrieval request | `ChargebackEvent` with `is_retrieval` | Send the documents in the Control Panel. Amex, Diners and Discover only |
| 3. Chargeback | `ChargebackEvent` | Accept or contest it before `due_date`, in the Control Panel or with REST 2.0 as below |
| 4. Response | `DisputeFileResult`, `DisputeActionResult` | Results of the REST 2.0 calls |
| 5. Outcome | `ChargebackEvent` again | Read `status_category` and `status_code` |

- **Contesting with REST 2.0** covers Visa and Mastercard payments that Nuvei acquired. Call `disputes.upload_file` with a PDF of up to 2 MB, wait for `DisputeFileResult`, then call `disputes.respond(entity_id, event.dispute_id, "REJECT", {"files": [result.image_id], ...})`. The other actions are `"ACCEPT"` and `"PARTIAL"`. These calls are on `NuveiV2`, which is a beta version.
- **Answering an alert** — `ALERT_DECISIONS[event.alert_type]` lists the decisions Ethoca accepts and the refund indicators allowed with each. Check `result.status` in the answer: Nuvei reports a refused decision there, with `status` still `SUCCESS`, so nothing is raised.
- **Status category** says who has the money, not whether the case is closed. `Regular`: taken from you, whether the case is open or lost. `cancelled`: back with you, because you contested it or won; it can still change. `Duplicate`: taken again, because you lost after contesting. For the exact stage use `status_code`, such as `FC-CLSD-MF`. Nuvei also sends `RDR-Refund` and `Soft_CB`. `status_category` is `None` when Nuvei sends nothing or a new value; the original is in `event.raw`.
- **Reason codes** — `find_reason_code("4837")` returns the card scheme, category and description. `DISPUTE_STATUSES` describes each `status_code`.
- `event.raw` holds the masked card number and the customer's email, so don't log it.

Nuvei's guides leave a few points unclear. They are listed in [open questions](https://github.com/krishanjangid/nuvei-python/blob/main/docs/rest2-open-questions.md).

---

## Configuration

### Hash Algorithm

```python
# Default is SHA-256; switch to MD5 if your account requires it
client = Nuvei(..., algorithm="md5")
```

### Environments

| Environment | Base URL |
|-------------|----------|
| `prod` | `https://secure.safecharge.com` |
| `test` | `https://ppp-test.nuvei.com` |

Always pass `environment`. Leaving it out still means production, with a `DeprecationWarning`; version 2.0.0 will require it. `None`, for example from an environment variable that isn't set, raises `ConfigurationError`.

The `int` and `qa` environments are deprecated.

### Timeouts, Proxies and Retries

```python
import httpx

client = Nuvei(
    ...,
    timeout=httpx.Timeout(30, connect=5),  # or a number of seconds; default 30
    max_retries=2,                         # default 0
)
```

- `max_retries` applies only to lookups such as `get_payment_status` and `get_user_upos`, after a failed connection, a timeout or an HTTP 5xx. Calls that move money or create something are never repeated, whatever you set.
- `http_client` takes your own `httpx.Client` (or `httpx.AsyncClient`), for example to use a proxy. Its timeout applies unless you also pass `timeout`. You close it yourself.
- `base_url` replaces the host, for example to reach a local mock server. It must use `https`, except on `localhost`.

### Callback URLs

Set the URLs once on the client, for example from your environment, and it sends them with every request that takes `urlDetails`:

```python
import os

client = Nuvei(
    ...,
    url_details={
        "notificationUrl": os.environ.get("NUVEI_WEBHOOK_URL"),  # None is skipped
        "successUrl": "https://shop.example.com/success",
        "failureUrl": "https://shop.example.com/failure",
    },
)
```

- The fields are `successUrl`, `failureUrl`, `pendingUrl`, `backUrl` and `notificationUrl`. Settle, refund, void, payout, `enroll_account` and `fund_account` send only `notificationUrl`.
- `urlDetails` in a request replaces the same fields for that request.
- If you set none, Nuvei uses the URL in your Control Panel. Webhooks for Control Panel events, such as chargebacks, are set up there and not in a request.
- 3D Secure has its own URLs, `methodNotificationUrl` and `notificationURL`. Pass them with the payment, as in Flow 3.

### Testing Webhooks Locally

Nuvei can't reach `localhost`. To receive real sandbox webhooks, open a tunnel to the port your app runs on, with either of these:

| Tool | Command | Setup |
|------|---------|-------|
| [Cloudflare Quick Tunnels](https://try.cloudflare.com/) | `cloudflared tunnel --url http://localhost:8000` | Install `cloudflared`. No account needed |
| [ngrok](https://ngrok.com/) | `ngrok http 8000` | Install `ngrok` and add the authtoken from your account |

Use the `https://` address it prints, plus the path of your webhook handler, as `notificationUrl`. Use tunnels only for testing, with sandbox keys.

To test your handler without Nuvei, sign a webhook yourself with a made-up secret and post it as a form:

```python
from nuvei import calculate_checksum

webhook = {  # in the order Nuvei signs them
    "totalAmount": "49.99",
    "currency": "USD",
    "responseTimeStamp": "2026-12-27.12:00:00",
    "PPP_TransactionID": "1001",
    "Status": "APPROVED",
    "productId": "NA",
}
webhook["advanceResponseChecksum"] = calculate_checksum(["test_secret", *webhook.values()])
```

### Context Manager

```python
# Auto-close the HTTP client
with Nuvei(...) as client:
    session = client.get_session_token()
```

---

## Error Handling

The SDK raises specific exceptions for different failure modes:

```python
from nuvei import APIError, AuthenticationError, ConnectError, UnknownOutcomeError

try:
    result = client.payments.payment(...)
except ConnectError:
    # The request was not sent. It is safe to try again.
    ...
except UnknownOutcomeError:
    # Timeout, dropped connection, HTTP 5xx, or an answer that is not JSON or has no status.
    # Nuvei may have processed the payment. Check before sending it again.
    ...
except AuthenticationError as e:
    # Wrong credentials or checksum
    print(f"Auth failed: {e.reason}")
except APIError as e:
    # Nuvei rejected the request
    print(f"API error {e.err_code} (HTTP {e.http_status}): {e.reason}")
    print(e.response_body)  # full response dict
```

> **Important**: Catch `UnknownOutcomeError` before `APIError`. An HTTP 5xx raises `ServerError`, which is both.

To find out what happened, look the payment up by the `clientUniqueId` you sent:

```python
from nuvei import is_approved

details = client.payments.get_transaction_details(clientUniqueId="order-1001")
if is_approved(details):
    ...  # the payment went through; do not send it again
```

If Nuvei has no such transaction, this raises `APIError` with `err_code` 9146. Soon after a timeout that can also mean the payment is still being processed, or is not searchable yet: in the sandbox an approved payment took about six seconds to appear. Check again before you charge the customer a second time.

`SessionExpiredError` and `InvalidRequestError` are kinds of `APIError`. `ConnectError` and `UnknownOutcomeError` are kinds of `TransportError`. Every SDK exception is a `NuveiError`.

A declined payment is returned, not raised. Check it with `is_approved(result)`, or create the client with `raise_on_decline=True` to get a `DeclinedError` when `transactionStatus` is `DECLINED` or `ERROR`. Lookups such as `get_payment_status` never raise it.

### Response Handling

Every API method returns the full response dict from Nuvei. Check these fields:

| Field | Description |
|-------|-------------|
| `status` | `"SUCCESS"` or `"ERROR"` — indicates if the request was processed |
| `errCode` | `0` for success, non-zero for errors |
| `reason` | Human-readable error description |
| `transactionStatus` | `"APPROVED"`, `"DECLINED"`, `"PENDING"`, `"REDIRECT"`, `"ERROR"` — actual transaction result |
| `transactionId` | Nuvei's unique transaction identifier |
| `authCode` | Authorization code from the issuer |
| `gwErrorCode` | Gateway-specific error code |
| `gwErrorReason` | Gateway-specific error description |

> **Important**: A `status: "SUCCESS"` means the request was processed — it does NOT mean the transaction was approved. Always check `transactionStatus` for the actual result.

For more details, see: [Nuvei Response Handling Guide](https://docs.nuvei.com/documentation/integration/response-handling/)

---

## Testing & Development

### Running Tests

```bash
pip install -e ".[dev]"
python -m pytest tests/ -v
```

### Testing Cards

Use these test card numbers in the **test** environment:

| Card Number | Brand | Behavior |
|-------------|-------|----------|
| `4761344136141390` | Visa | Approved |
| `5333395610225642` | Mastercard | Approved |
| `375510513169537` | Amex | Approved |
| `4008370896662369` | Visa | Declined |
| `4000173946194872` | Visa | Declined, insufficient funds |
| `4000020951595032` | Visa | 3DS frictionless, with `cardHolderName` `FL-BRW1` and an amount of 150 |
| `2221008123677736` | Mastercard | 3DS challenge, with `cardHolderName` `CL-BRW2` and an amount of 151 |

- **Expiry date**: Any future date (e.g. `12/2028`)
- **CVV**: Any 3 digits (e.g. `217`)

For the full list of testing cards, see: [Nuvei Testing Cards](https://docs.nuvei.com/documentation/integration/testing/testing-cards/)

### Testing with Postman

Nuvei provides a Postman collection for testing API calls interactively:

1. Import the Nuvei API collection into Postman
2. Set environment variables: `merchantId`, `merchantSiteId`, `merchantSecretKey`
3. Use the collection to test individual endpoints and verify responses

For details, see: [Testing APIs with Postman](https://docs.nuvei.com/documentation/integration/testing/testing-apis-with-postman/)

---

## Helpful Resources

| Resource | Link |
|----------|------|
| **Nuvei API v1.0 Reference** | [Main API Docs](https://docs.nuvei.com/api/main/indexMain_v1_0.html?json#Introduction) |
| **Advanced API Reference** | [Advanced API Docs](https://docs.nuvei.com/api/advanced/indexAdvanced.html?json#Introduction) |
| **Response Handling** | [Response Handling Guide](https://docs.nuvei.com/documentation/integration/response-handling/) |
| **Webhooks (DMN)** | [Webhook Documentation](https://docs.nuvei.com/documentation/integration/webhooks/) |
| **Testing Cards** | [Testing Cards Reference](https://docs.nuvei.com/documentation/integration/testing/testing-cards/) |
| **Testing with Postman** | [Postman Guide](https://docs.nuvei.com/documentation/integration/testing/testing-apis-with-postman/) |
| **3D Secure** | [3DS Documentation](https://docs.nuvei.com/documentation/features/3d-secure/) |
| **Financial Operations** | [Financial Ops Guide](https://docs.nuvei.com/documentation/features/financial-operations/) |
| **Subscription/Rebilling** | [Subscription Docs](https://docs.nuvei.com/documentation/features/subscription-rebilling/) |
| **Authentication** | [Auth Documentation](https://docs.nuvei.com/documentation/features/authentication/) |
| **Checksum Tool** | [Online Checksum Calculator](https://docs.nuvei.com/checksum-tool/) |

---

## Contributing

Contributions are welcome! If you find a bug, have a feature request, or want to improve the SDK:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/my-feature`)
3. Commit your changes and add tests
4. Open a pull request with a title such as `fix: ...` or `feat: ...`. The title sets the next version and goes in the changelog

For bugs or questions, [open an issue](https://github.com/krishanjangid/nuvei-python/issues).

---

## Changelog

See [CHANGELOG.md](https://github.com/krishanjangid/nuvei-python/blob/main/CHANGELOG.md) for a full list of changes in each release.

---

## License

MIT — see [LICENSE](https://github.com/krishanjangid/nuvei-python/blob/main/LICENSE) for details.

---

<p align="center">
  Made with Python & ❤️ by <a href="https://github.com/krishanjangid">KK Jangid</a>
</p>
