# Open questions

Things Nuvei's documentation leaves unclear and that nobody has confirmed against the real service. REST 2.0 needs an API key, and dispute events need a real dispute. The SDK follows the documentation as written until one of these is answered.

If you can confirm one, please [open an issue](https://github.com/krishanjangid/nuvei-python/issues/new). Leave out keys, card numbers and customer details.

## REST 2.0

| Question | What Nuvei's docs say | What the SDK does now | What would change |
|---|---|---|---|
| What goes in `files` of a dispute action? | The [dispute guide](https://docs.nuvei.com/documentation/additional-links/rest-2-0/features/dispute-management/) says the `ImageId` from the image callback. Its example is a GUID, which looks like the upload's `correlationId` | Sends what you pass. The README says `ImageId` | The README and the dispute test |
| Is the paging limit for disputes tied to `retrieve_files`? | The same guide names the parameter `retrieve_files`, then `retrieveImages` for the limit of 10 per page | Sends `retrieve_files`, as in the OpenAPI file | The parameter name |
| Does a dispute action return `result`? | The OpenAPI file requires it. The guide's example has only `disputeEventId` | Accepts both | The response type |

## Subscriptions

| Question | What Nuvei's docs say | What the SDK does now | What would change |
|---|---|---|---|
| Do real subscription webhooks verify with `verify_subscription_webhook`? | The [rebilling guide](https://docs.nuvei.com/documentation/features/subscription-rebilling/) signs every value in order, then the secret key. It prints a checksum but hides the secret, so its example can't be repeated | Follows the text | The order, or which fields are left out |

## Dispute events and alerts

| Question | What Nuvei's docs say | What the SDK does now | What would change |
|---|---|---|---|
| Do real events verify with `verify_event_webhook`? | The [events guide](https://docs.nuvei.com/documentation/integration/webhooks/control-panel) has one signed example. Its text says to join the values, but its checksum covers the whole body | Hashes the secret and the raw body, which matches the example | The function would accept the other form too |
| Is the category field `ChargebackStatusCategory` or `StatusCategory`? | The same guide uses both | `parse_dispute_event` reads both | One name could be dropped |
| Which ID is `alertDetails.correlationId` in `/preDisputeDecision`? | The [pre-chargeback guide](https://docs.nuvei.com/documentation/features/financial-operations/pre-chargeback/) says "the identifier of the related Ethoca alert". Its example is a GUID, like `EventCorrelationId`; `EthocaId` is not one | Sends what you pass | The README would name the field |
| Should a failed `/preDisputeDecision` raise? | The answer can be `status: SUCCESS` with `result.status: failure` and a list of errors | Returns the answer without raising | It would raise `APIError` |
