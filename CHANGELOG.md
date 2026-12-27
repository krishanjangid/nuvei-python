# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/), and this project adheres to [Semantic Versioning](https://semver.org/).

## [1.2.0](https://github.com/krishanjangid/nuvei-python/compare/v1.1.0...v1.2.0) (2026-12-27)


### Features

* add timeout, retry, base URL and httpx client options ([6777e44](https://github.com/krishanjangid/nuvei-python/commit/6777e44f16ef2454c0b5431d42fa38ffe2538cf8))
* add transaction lookup, P2P, Google Pay domain and pre-dispute calls ([45247a0](https://github.com/krishanjangid/nuvei-python/commit/45247a0173de9d2795a559872f3920f5bf3fadc3))
* tell rejected, not sent and unknown outcomes apart by exception type ([d0df72e](https://github.com/krishanjangid/nuvei-python/commit/d0df72e1ce0ee4a01b326ffaff919417bd3b8ea2))


### Bug Fixes

* accept genuine DMNs and reject malformed ones without raising ([fe6edea](https://github.com/krishanjangid/nuvei-python/commit/fe6edeac9c7528ac6a0cc4d8f1774fca8c8b2983))
* raise SDK errors for non-JSON responses ([9928321](https://github.com/krishanjangid/nuvei-python/commit/992832183958294011db9d8b9c1be7882e039c9f))
* sign every URL and filter subscriptions by status ([831661c](https://github.com/krishanjangid/nuvei-python/commit/831661c3dacacd128c1f88ac77c60aac9dae8099))
* sign request values exactly as they are sent ([14d8960](https://github.com/krishanjangid/nuvei-python/commit/14d89608c0f98d5fdc0298b7083291309ca68799))


### Documentation

* describe the 3D Secure flows Nuvei documents ([d286281](https://github.com/krishanjangid/nuvei-python/commit/d28628154e8e689de6ff847330a2c0396701675d))
* list every documented Nuvei method and page with its status ([ddc096d](https://github.com/krishanjangid/nuvei-python/commit/ddc096da451b6d4714d6575c07c8d255ef56f2da))

## [1.1.0] - 2026-12-27

### Added

- `InvalidResponseError`, a `TransportError` with `http_status` and `body_excerpt`
- `payments.get_transaction_details`, `payments.p2p_payment`, `disputes.pre_dispute_decision`, and `google_pay` with `register_domains`, `unregister_domains` and `get_registered_domains`
- `ConnectError` (not sent) and `UnknownOutcomeError` (may have been processed), both kinds of `TransportError`
- `ServerError` for an HTTP 5xx without a Nuvei error; it is both an `UnknownOutcomeError` and an `APIError`
- `SessionExpiredError` and `InvalidRequestError`, both kinds of `APIError`, and `APIError.http_status`
- `max_retries` on the client, for lookups only, and `http_client` and `base_url`; `timeout` also accepts `httpx.Timeout`
- `is_approved(response)`, and `raise_on_decline=True` on the client, which raises `DeclinedError`
- `ConfigurationError`, which is also a `ValueError`
- Amounts and other request values can be `Decimal`; they are sent and signed as plain strings

### Fixed

- A response that is not a JSON object, such as a gateway's HTML error page, raises `InvalidResponseError` instead of `json.JSONDecodeError` or `AttributeError`
- Request data that cannot be sent as JSON raises `ValidationError` instead of `TypeError` or `ValueError`
- An unknown `environment` raises `ConfigurationError`; code that catches `ValueError` keeps working
- `verify_webhook` accepts genuine DMNs it used to reject: other spellings of `PPP_TransactionID`, one-item lists from `parse_qs`, an undecoded `+` in `productId`, and an upper-case digest
- `verify_webhook` and `verify_webhook_generic` treat malformed input as a failed check instead of raising `TypeError`
- `verify_webhook` rejects a DMN that repeats a signed parameter with a different value
- An unsupported `algorithm` or `secret_position` raises `ConfigurationError` instead of being accepted

- The checksum covers the values that are sent. This changes the signature for these inputs, which were signed wrongly before:
  - `0`, which was left out
  - objects and lists such as `apmData` and `planIds`, which were signed as Python text; their values are now joined in the order sent
  - `str` enum members, which were signed by name instead of value

- Settle, refund and void with more than `notificationUrl` in `urlDetails` no longer fail with "Invalid checksum". Nuvei signs the success, failure, pending and notification URLs, in that order
- `get_subscriptions_list` can filter by status, with `subscriptionStatuses`. The old name, `subscriptionStatus`, always failed, and now raises `ValidationError`
- The README's test cards behave as described; two of them did not
- `status: "ERROR"` raises `APIError` even when `errCode` is 0; it was returned as a success
- `errCode` sent as text is converted to `int`
- Invalid checksum, merchant ID and merchant site ID errors raise `AuthenticationError` on every call, not only `getSessionToken`
- Using a closed client raises `NuveiError` instead of `RuntimeError`

### Deprecated

- `float` in a signed field gives a `DeprecationWarning` and will be rejected in 2.0.0. Use `str` or `Decimal`
- These give a `DeprecationWarning` and will be removed in 2.0.0:
  - `request_validation` and `auto_inject_ip`, which never did anything
  - the `int` environment, which is the same as `test`, and `qa`, which is not a Nuvei environment
  - `client.session_token`, which no request uses
  - `subscriptions.get_subscription_plans`, whose endpoint Nuvei no longer serves; use `get_plans_list`
  - `COUNTRY_CODES`, `CURRENCIES` and `LOCALES`, which the SDK never used

### Changed

- `APIError.err_code` holds only Nuvei codes. For an HTTP error without one it is `-1`, not the HTTP status; read `http_status` instead
- A `bool` in a signed field raises `ValidationError`, because it never matched what was sent. Pass `"true"` or `"false"`
- Package metadata uses an SPDX licence expression, and the version is read from `nuvei/__init__.py` only
- Python 3.14 is tested and listed as supported
- Each endpoint is defined once and used by both clients. The `Async*Service` names remain as aliases of the shared classes
- README and docstrings describe the two 3D Secure flows Nuvei documents, and list the endpoints the SDK does not cover

## [1.0.2] - 2026-03-12

### Improved

- Updated README badges: pepy.tech total downloads, latest version label, raw issue count, contributor count, GitHub follows

## [1.0.1] - 2026-03-12

### Improved

- Added shields.io badges (PyPI version, Python versions, license, CI status)
- Added quick links / table of contents for easier navigation
- Added Python version requirement note
- Added contributing guide with issue link
- Added changelog reference section
- Added footer attribution

## [1.0.0] - 2026-03-12

### Added

- Sync and async clients (`Nuvei`, `AsyncNuvei`) powered by `httpx`
- Authentication: `getSessionToken`
- Orders: `openOrder`, `updateOrder`, `getOrderDetails`
- Payments: `payment`, `paymentCC`, `paymentAPM`, `initPayment`, `getPaymentStatus`, `accountCapture`, `getMcpRates`, `getDccDetails`
- Financial operations: `settleTransaction`, `refundTransaction`, `voidTransaction`, `payout`, `getPayoutStatus`
- 3D Secure: `authorize3d`, `verify3d`, `dynamic3D`
- Card operations: `cardTokenization`, `getCardDetails`
- User management: `createUser`, `updateUser`, `getUserDetails`
- UPO management: `addUPOCreditCard`, `addUPOCreditCardByTempToken`, `addUPOCreditCardByToken`, `addUPOAPM`, `editUPOCC`, `editUPOAPM`, `getUserUPOs`, `deleteUPO`, `suspendUPO`, `enableUPO`, `getMerchantPaymentMethods`
- Subscriptions: `createPlan`, `editPlan`, `getPlansList`, `createSubscription`, `editSubscription`, `cancelSubscription`, `getSubscriptionsList`, `getSubscriptionPlans`
- Advanced APM: `addBankAccount`, `enrollAccount`, `fundAccount`, `getAccountDetails`, `getDocumentUrl`
- Webhook/DMN verification (`verify_webhook`, `verify_webhook_generic`)
- SHA-256 and MD5 checksum support
- Full type annotations with `py.typed` marker (PEP 561)
- Comprehensive test suite (183 tests)
