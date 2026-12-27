# Open questions

Things Nuvei's documentation leaves unclear and that nobody has confirmed against the real service. REST 2.0 needs an API key, and dispute events need a real dispute. The SDK follows the documentation as written until one of these is answered.

If you can confirm one, please [open an issue](https://github.com/krishanjangid/nuvei-python/issues/new). Leave out keys, card numbers and customer details.

## REST 2.0

| Question | What Nuvei's docs say | What the SDK does now | What would change |
|---|---|---|---|
| What goes in `files` of a dispute action? | The [dispute guide](https://docs.nuvei.com/documentation/additional-links/rest-2-0/features/dispute-management/) says the `ImageId` from the image callback. Its example is a GUID, which looks like the upload's `correlationId` | Sends what you pass. The README says `ImageId` | The README and the dispute test |
| Is the paging limit for disputes tied to `retrieve_files`? | The same guide names the parameter `retrieve_files`, then `retrieveImages` for the limit of 10 per page | Sends `retrieve_files`, as in the OpenAPI file | The parameter name |
| Does a dispute action return `result`? | The OpenAPI file requires it. The guide's example has only `disputeEventId` | Accepts both | The response type |
| Are string values accepted for booleans and whole numbers? | Many guides send `"true"` and `"24"`, such as [card on file](https://docs.nuvei.com/documentation/additional-links/rest-2-0/features/card-flows-operations/card-on-file/). The OpenAPI file has booleans and integers | Sends what you pass. The types ask for real booleans and integers | The types would also allow strings |
| Is a network token sent as `networkTokens` or `networkToken`? | The text of the [network token guide](https://docs.nuvei.com/documentation/additional-links/rest-2-0/network-token-processing/) and the OpenAPI file say `networkToken`. The guide's examples send `networkTokens` | The types have `networkToken` | The field name |
| Where does Click to Pay's `threeD` go? | The [Click to Pay guide](https://docs.nuvei.com/documentation/digital-wallets/click-to-pay/) puts `threeD` and `merchantTransactionId` inside `networkToken.providerData`. The OpenAPI file has only `correlationId` there, and `threeD` one level up | The types follow the OpenAPI file. Use `extra_body` for the guide's form | Two fields would be added to `providerData` |
| Can `store` go inside `card`? | The 3D Secure example in the [zero-authorization guide](https://docs.nuvei.com/documentation/additional-links/rest-2-0/features/card-flows-operations/zero-authorization/) puts it there. The other example and the OpenAPI file have it in `paymentOption` | The types have it in `paymentOption` | `store` would be added to the card type |
| Can a payment token be updated with `usageIntent: "addCard"`? | The [payment token guide](https://docs.nuvei.com/documentation/additional-links/rest-2-0/features/payment-tokens/) sends it. The OpenAPI file allows only `recurring` and `unscheduled` | The type allows those two | `addCard` would be added |
| What does creating a token for a bank account return? | The same guide puts `alternativePaymentMethod` and `result` inside `paymentToken`. The OpenAPI file has `paymentOption` there and `result` beside it | Returns the answer as it came. The type follows the OpenAPI file, and a failure inside `paymentToken` is not noticed | The type, and where the status is read |
| Is a buyer's single token returned as `paymentToken` or `paymentTokens`? | The [buyer guide](https://docs.nuvei.com/documentation/additional-links/rest-2-0/features/buyer-management/) shows `paymentTokens`. The OpenAPI file has `paymentToken` | Returns the answer as it came. The type has `paymentToken` | The response type |
| Does a payout accept `isMoto`? | The card example in the [payout guide](https://docs.nuvei.com/documentation/additional-links/rest-2-0/features/financial-operations/payout/) sends it. The OpenAPI file has it only for payments | Not in the payout type | The field would be added |
| Where does `usageIntent` go for a later Skrill 1-Tap payment without a token? | The [Skrill guide](https://docs.nuvei.com/documentation/additional-links/rest-2-0/apms/skrill-2/) puts it in `paymentOption`. The OpenAPI file doesn't have it there | Not in that type | The field would be added |
| Is Skrill's account field `accountId` or `accoundId`? | The Skrill guide says `accountId`. The [table of payment methods](https://docs.nuvei.com/documentation/additional-links/rest-2-0/apms/apm-input-parameters/) says `accoundId`, probably a typing error | Sends what you pass | Nothing in the SDK |
| Where does `webhookUrl` go for an ACH payment? | The [ACH guide](https://docs.nuvei.com/documentation/additional-links/rest-2-0/apms/ach/) names `urlDetails.webhookUrl`, but its examples put `urlDetails` inside `buyerDetails` | Sends `urlDetails` at the top level, as in the OpenAPI file | Nothing, unless Nuvei only reads the other place |
| Which values do `cardHolderEntityType` and `identificationType` take? | The [account funding guide](https://docs.nuvei.com/documentation/additional-links/rest-2-0/features/financial-operations/account-funding-transactions/) says `b` or `i`, and `Passport`. The OpenAPI file has `Business` or `Individual`, and `PassportNumber` | The types follow the OpenAPI file | The allowed values |
| Is the body hash in a webhook signature joined as bytes or as hex? | The [webhook guide](https://docs.nuvei.com/documentation/additional-links/rest-2-0/integration/webhooks/) doesn't say | `verify_webhook` accepts both | The other form would be dropped |
| How do the order calls know which order you mean? | Neither [get order status](https://docs.nuvei.com/api/v2/main/docs/order/get-orders-status) nor [update order](https://docs.nuvei.com/api/v2/main/docs/order/patch-order) has an order ID in the reference | Sends exactly what is documented, with no ID | A parameter would be added |
| What does `actionRequired` ask you to do? | The OpenAPI file lists the status, with `actionDetails`. The [response guide](https://docs.nuvei.com/documentation/additional-links/rest-2-0/integration/response-handling/) doesn't explain it | Returns the answer | The README would say what to do |
| Do `GET /buyers` and the `/network-tokens` calls exist? | The same guide lists them. The OpenAPI files don't | No methods for them | Four methods would be added |

## Subscriptions

| Question | What Nuvei's docs say | What the SDK does now | What would change |
|---|---|---|---|
| Do real subscription webhooks verify with `verify_subscription_webhook`? | The [rebilling guide](https://docs.nuvei.com/documentation/features/subscription-rebilling/) signs every value in order, then the secret key. It prints a checksum but hides the secret, so its example can't be repeated | Follows the text | The order, or which fields are left out |

## Withdrawals

| Question | What Nuvei's docs say | What the SDK does now | What would change |
|---|---|---|---|
| Do real withdrawal webhooks verify with `verify_withdrawal_webhook`? | The [withdrawal guide](https://docs.nuvei.com/documentation/integration/webhooks/withdrawal-dmns/) signs every value in order, then the secret key | Follows the text. Nuvei sends these to an address set on the account, so none has been received | The order, or which fields are left out |

## Dispute events and alerts

| Question | What Nuvei's docs say | What the SDK does now | What would change |
|---|---|---|---|
| Do real events verify with `verify_event_webhook`? | The [events guide](https://docs.nuvei.com/documentation/integration/webhooks/control-panel) has one signed example. Its text says to join the values, but its checksum covers the whole body | Hashes the secret and the raw body, which matches the example | The function would accept the other form too |
| Is the category field `ChargebackStatusCategory` or `StatusCategory`? | The same guide uses both | `parse_dispute_event` reads both | One name could be dropped |
| Which ID is `alertDetails.correlationId` in `/preDisputeDecision`? | The [pre-chargeback guide](https://docs.nuvei.com/documentation/features/financial-operations/pre-chargeback/) says "the identifier of the related Ethoca alert". Its example is a GUID, like `EventCorrelationId`; `EthocaId` is not one | Sends what you pass | The README would name the field |
| Should a failed `/preDisputeDecision` raise? | The answer can be `status: SUCCESS` with `result.status: failure` and a list of errors | Returns the answer without raising | It would raise `APIError` |

## Where the REST 1.0 reference and the sandbox disagree

The SDK follows the sandbox here. The question for Nuvei is which one is right in production.

| Question | What Nuvei's docs say | What the sandbox does | What would change |
|---|---|---|---|
| What are the keys of `numOfPMsRange` and `netDepositRange` in the withdrawal lookups? | `fromNumOfPMs` and `toNumOfPMs`, `fromNetDeposit` and `toNetDeposit` | Accepts a signature over `from` and `to` | The signed fields and the types |
| Is the note on a withdrawal order `comment` or `comments`? | The [advanced reference](https://docs.nuvei.com/api/advanced/indexAdvanced.html) says `comments` for `/settleWithdrawalOrder` and `comment` elsewhere | Accepts a signature over `comment` | The signed field and the type |
| Are `firstName` and `lastName` required in `/createUser`? | Required | Creates the user without them | They would be required in the type |
| Are IDs such as `orderId`, `userId` and `userPaymentOptionId` text or numbers in answers? | Mostly text | Sends numbers from `/openOrder`, `/createUser` and `/getUserUPOs` | The types allow both, so one would be dropped |
