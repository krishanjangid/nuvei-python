# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/), and this project adheres to [Semantic Versioning](https://semver.org/).

## [1.4.1](https://github.com/krishanjangid/nuvei-python/compare/v1.4.0...v1.4.1) (2026-12-27)


### Documentation

* add example scripts and link the example apps ([#33](https://github.com/krishanjangid/nuvei-python/issues/33)) ([8772d44](https://github.com/krishanjangid/nuvei-python/commit/8772d443305b4a6f35da39e65449be4430886ce3))

## [1.4.0](https://github.com/krishanjangid/nuvei-python/compare/v1.3.0...v1.4.0) (2026-12-27)


### Features

* add types for REST 1.0 requests and responses ([#29](https://github.com/krishanjangid/nuvei-python/issues/29)) ([26de761](https://github.com/krishanjangid/nuvei-python/commit/26de761be7cae6e4acb59a0d9f0032cfb4d862cf))
* parse dispute events and look up chargeback reason codes ([#24](https://github.com/krishanjangid/nuvei-python/issues/24)) ([08c318a](https://github.com/krishanjangid/nuvei-python/commit/08c318a2f0fded2ab3b8831461728337e2f4aeee))
* verify subscription webhooks, add the Paze lookup and test every REST 1.0 guide ([#25](https://github.com/krishanjangid/nuvei-python/issues/25)) ([8ac83d2](https://github.com/krishanjangid/nuvei-python/commit/8ac83d2abc400550a94ec5b0d51a1c6942fe5f04))


### Bug Fixes

* refuse answers without a status and warn when environment is left out ([#27](https://github.com/krishanjangid/nuvei-python/issues/27)) ([df6bbae](https://github.com/krishanjangid/nuvei-python/commit/df6bbae7e5fd100a80456b651171363b2b129145))


### Documentation

* say the package is unofficial and which API to use ([#32](https://github.com/krishanjangid/nuvei-python/issues/32)) ([68258e5](https://github.com/krishanjangid/nuvei-python/commit/68258e5e7b8be098b468cc307bdd9bba93c8e90e))
* say the package supports REST 2.0 ([#23](https://github.com/krishanjangid/nuvei-python/issues/23)) ([9cb26e0](https://github.com/krishanjangid/nuvei-python/commit/9cb26e0cd625b221dde096dbbcd68b44485ccb12))

## [1.3.0](https://github.com/krishanjangid/nuvei-python/compare/v1.2.0...v1.3.0) (2026-12-27)


### Features

* add a beta client for the REST 2.0 API ([#13](https://github.com/krishanjangid/nuvei-python/issues/13)) ([a46994c](https://github.com/krishanjangid/nuvei-python/commit/a46994cf7dba4b8f79aea681985071a8ef01bcd8))
* add signed links to the payment and withdrawal pages ([#21](https://github.com/krishanjangid/nuvei-python/issues/21)) ([da0ed6c](https://github.com/krishanjangid/nuvei-python/commit/da0ed6c3f2e8636f0e543b5fcb8df4d69c80b653))
* add the withdrawal API and withdrawal webhook check ([#20](https://github.com/krishanjangid/nuvei-python/issues/20)) ([3f4d008](https://github.com/krishanjangid/nuvei-python/commit/3f4d0081078d1da500f2614812574ccef8f9a29d))

## [1.2.0](https://github.com/krishanjangid/nuvei-python/compare/v1.1.0...v1.2.0) (2026-12-27)


### Features

* add default callback URLs and Google Pay merchant info ([#19](https://github.com/krishanjangid/nuvei-python/issues/19)) ([b92bbaf](https://github.com/krishanjangid/nuvei-python/commit/b92bbaf89cf15f9b80b47622e833eb4bbbf83fcd))
* verify Control Panel event webhooks and document wallets ([#17](https://github.com/krishanjangid/nuvei-python/issues/17)) ([43b397d](https://github.com/krishanjangid/nuvei-python/commit/43b397df217d8fd5877fb7e55f7f549f2809d611))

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
