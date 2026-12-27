"""The shapes of REST 1.0 requests and responses, with Nuvei's own field names.

A type is named after its endpoint: ``PaymentRequest`` and ``PaymentResponse`` belong to ``/payment``.
They follow https://docs.nuvei.com/api/main/indexMain_v1_0.html, https://docs.nuvei.com/api/advanced/indexAdvanced.html
and the sandbox's answers. Where those disagree on a type, both are allowed.
"""

from __future__ import annotations

from decimal import Decimal
from typing import Any, TypedDict, Union

Amount = Union[str, Decimal]


class ClientFields(TypedDict, total=False):
    """Fields the client adds to a request that needs them, unless you set them."""

    merchantId: str
    merchantSiteId: str
    clientRequestId: str
    timeStamp: str
    checksum: str
    sourceApplication: str
    webMasterId: str


# Parts of requests


class Account(TypedDict, total=False):
    age: str
    lastChangeDate: str
    lastChangeInd: str
    registrationDate: str
    passwordChangeDate: str
    resetInd: str
    purchasesCount6M: str
    addCardAttempts24H: str
    transactionsCount24H: str
    transactionsCount1Y: str
    cardSavedDate: str
    cardSavedInd: str
    addressFirstUseDate: str
    addressFirstUseInd: str
    nameInd: str
    suspiciousActivityInd: str


class AccountLastModified(TypedDict, total=False):
    password: str
    email: str
    listing: str
    login: str
    address: str


class Addendums(TypedDict, total=False):
    localPayment: LocalPayment
    externalAuthorizationData: ExternalAuthorizationData
    airlines: Airlines
    marketplace: Marketplace
    l23processingData: L23processingData
    lodging: Lodging


class AdditionalCardPaymentDataVisa(TypedDict, total=False):
    PointOfServiceEntryModeCode: str
    PointOfServiceEntryConditionCode: str
    ResponseCode: str
    AdditionalPOSInformation: AdditionalPOSInformation
    AuthorisationCharacteristicsIndicator: str


class AdditionalPOSInformation(TypedDict, total=False):
    TerminalType: str
    TerminalEntryCapability: str
    CardholderIDMethodIndicator: str
    ChipConditionCode: str
    SpecialConditionIndicator: str
    ChipTransactionIndicator: str
    ChipCardAuthenticationReliabilityIndicator: str


class Airlines(TypedDict, total=False):
    reservationDetails: ReservationDetails
    passengerDetails: list[PassengerDetail]
    flightLegDetails: list[FlightLegDetail]


class AlertDetails(TypedDict, total=False):
    correlationId: str
    alertReceivedDate: str


class AmountDetails(TypedDict, total=False):
    totalShipping: Amount
    totalHandling: Amount
    totalDiscount: Amount
    totalTax: Amount
    nationalTaxAmount: Amount
    dutyAmount: Amount
    vatOrTaxAmount: Amount
    taxAmount: Amount


class AmountRange(TypedDict, total=False):
    fromAmount: Amount
    toAmount: Amount
    currency: str


class BankAccount(TypedDict, total=False):
    accountNumber: str
    routingNumber: str
    bankName: str


class BillingAddress(TypedDict, total=False):
    country: str
    email: str
    firstName: str
    lastName: str
    address: str
    cell: str
    phone: str
    zip: str
    city: str
    state: str
    county: str
    countryCode: str
    middleName: str
    addressLine2: str
    addressLine3: str
    address2: str
    language: str
    dateOfBirth: str
    homePhone: str
    workPhone: str
    addressMatch: str
    streetNumber: str
    identificationTypeCode: str
    identificationValue: str


class BrowserDetails(TypedDict, total=False):
    acceptHeader: str
    ip: str
    javaEnabled: str | bool
    javaScriptEnabled: str | bool
    language: str
    colorDepth: str
    screenHeight: str
    screenWidth: str
    timeZone: str
    userAgent: str


class Card(TypedDict, total=False):
    cardNumber: str
    expirationMonth: str
    expirationYear: str
    cardHolderName: str
    CVV: str
    selectedBrand: str
    threeD: ThreeD
    externalToken: ExternalToken
    storedCredentials: StoredCredentials
    brand: str
    last4Digits: str
    acquirerId: str
    ccTempToken: str
    billingAddress: BillingAddress
    deviceDetails: DeviceDetails


class CardData(TypedDict, total=False):
    cardNumber: str
    cardHolderName: str
    expirationMonth: str
    expirationYear: str
    CVV: str
    selectedBrand: str


class CardHolderNameVerification(TypedDict, total=False):
    performNameVerification: str


class ClientInfo(TypedDict, total=False):
    uniqueAccountIdentifierClient: UniqueAccountIdentifierClient
    accountRegistrationDate: str
    accountLastModified: AccountLastModified
    numberOfTrades: str
    volumeOfTrades: str


class CompanyDetails(TypedDict, total=False):
    taxId: str


class CreationDate(TypedDict, total=False):
    fromDate: str
    toDate: str


class CurrencyConversion(TypedDict, total=False):
    type: str
    originalAmount: Amount
    originalCurrency: str


class DateRange(TypedDict, total=False):
    fromDate: str
    toDate: str


class DecisionDetails(TypedDict, total=False):
    decisionDescription: str
    refundIndicator: str


class Detail(TypedDict, total=False):
    executionTime: str


class DeviceDetails(TypedDict, total=False):
    ipAddress: str
    deviceType: str
    deviceName: str
    deviceOS: str
    browser: str
    deviceManufacturerIdentifier: str


class DocumentDetails(TypedDict, total=False):
    documentNumber: str
    type: str
    validTo: str
    issuingState: str


class DynamicDescriptor(TypedDict, total=False):
    merchantName: str
    merchantPhone: str


class EndAfter(TypedDict, total=False):
    day: str
    month: str
    year: str


class EndDate(TypedDict, total=False):
    fromDate: str
    toDate: str


class ExecutionTimeRange(TypedDict, total=False):
    fromDate: str
    toDate: str


class ExternalAuthorizationData(TypedDict, total=False):
    ApprovalCode: str
    FormOfPaymentTransactionIdentifier: str
    CardVerificationValueResult: str
    TimeOfIssue: str
    DateOfIssue: str
    BSPCountryCode: str
    SourceOfApprovalCode: str
    RetrievalReferenceNumber: str
    SystemTraceAuditNumber: str
    AdditionalCardPaymentDataVisa: AdditionalCardPaymentDataVisa


class ExternalMpi(TypedDict, total=False):
    cavv: str
    dsTransID: str
    eci: str
    exemptionRequestReason: str
    externalTokenProvider: str
    challengePreference: str
    threeDProtocolVersion: str


class ExternalSchemeDetails(TypedDict, total=False):
    transactionId: str
    brand: str
    initial3DSData: Initial3DSData


class ExternalToken(TypedDict, total=False):
    externalTokenProvider: str
    cryptogram: str
    mobileToken: str
    eciProvider: str
    networkTokenNumber: str
    networkTokenCryptogram: str
    tokenAssuranceLevel: str
    tokenRequestorId: str
    providerCorrelationId: str
    providerTransactionId: str
    providerFlowId: str


class ExternalTokenProvider(TypedDict, total=False):
    externalTokenProvider: str
    isDecryptService: str
    externalTokenData: str
    cardType: str


class FlightLegDetail(TypedDict, total=False):
    legAirlineCode: str
    departureDate: str
    departureAirport: str
    destinationAirport: str
    fareBasisCode: str
    seatClass: str
    serviceClass: str
    airlineCode: str
    flightNumber: str
    arrivalDate: str
    departureCountry: str
    departureCity: str
    destinationCountry: str
    destinationCity: str
    type: str
    flightType: str
    ticketDeliveryMethod: str
    ticketDeliveryRecipient: str
    stopOverCode: str
    departureTaxAmount: Amount
    departureTaxCurrency: str
    fareAmount: Amount
    feeAmount: Amount
    taxAmount: Amount
    layoutIntegererval: str


class GovernmentId(TypedDict, total=False):
    idType: str
    issuingGovernment: IssuingGovernment
    number: str


class Initial3DSData(TypedDict, total=False):
    eci: str
    dsTransId: str
    acsTransId: str
    rebillExpiry: str
    rebillFrequency: str
    threeDSReqPriorAuthTimestamp: str


class IssuingGovernment(TypedDict, total=False):
    country: str
    isState: str
    isCountry: str
    state: str


class Item(TypedDict, total=False):
    name: str
    type: str
    price: Amount
    quantity: str
    groupId: str
    discount: Amount
    discountRate: str
    shipping: Amount
    shippingTax: Amount
    shippingTaxRate: str
    tax: Amount
    taxRate: str
    imageUrl: str
    productUrl: str
    MPSellerId: str
    MPSellerCountry: str
    commodityCode: str
    description: str
    productCode: str
    unitMeasure: str
    vatOrTaxAmount: Amount
    vatOrTaxRate: str
    totalAmount: Amount
    taxType: str
    quantityExponentIndicator: str
    discountRateExponent: str
    discountTreatmentCode: str
    creditIndicator: str
    extendedAmount: Amount


class KbaAnswer(TypedDict, total=False):
    key: str
    value: str


class L23processingData(TypedDict, total=False):
    taxIndicator: str
    customerCode: str
    merchantVATRegNum: str
    customerVATRegNum: str
    summaryCommodityCode: str
    destinationZip: str
    shipFromZip: str
    destinationCountryCode: str
    uniqueVATReference: str
    orderDate: str
    vatOrTaxRate: str
    lineItemCount: str
    lineItemCountTax: str
    taxItems: list[TaxItem]
    items: list[Item]
    amountDetails: AmountDetails


class LocalPayment(TypedDict, total=False):
    numberOfInstallments: str
    nationalId: str
    installmentType: str
    debitType: str
    minNumberofInstallments: str
    maxNumberofInstallments: str
    vatAmount: Amount
    nationalConsumptionTaxAmount: Amount
    taxAmountBase: Amount
    tipAmount: Amount
    taxCurrencyCodeBase: str
    airportChargeAmount: Amount


class Lodging(TypedDict, total=False):
    reservationDetails: ReservationDetails


class Marketplace(TypedDict, total=False):
    description: str
    sellerInfo: list[SellerInfo]
    clientInfo: list[ClientInfo]


class MerchantDetails(TypedDict, total=False):
    customField1: str
    customField15: str
    customField2: str
    customField3: str
    customField4: str
    customField5: str
    customField6: str
    customField7: str
    customField8: str
    customField9: str
    customField10: str
    customField11: str
    customField12: str
    customField13: str
    customField14: str


class OpenAmount(TypedDict, total=False):
    min: Amount
    max: Amount


class OrderAmountRange(TypedDict, total=False):
    fromAmount: Amount
    toAmount: Amount
    currency: str


class PassengerDetail(TypedDict, total=False):
    passengerName: str
    passportNumber: str
    customerCode: str
    frequentFlyerCode: str
    title: str
    firstName: str
    lastName: str
    middleName: str
    dateOfBirth: str
    phoneNumber: str
    fullName: str


class PaymentOption(TypedDict, total=False):
    alternativePaymentMethod: dict[str, Any]
    card: Card
    userPaymentOptionId: str
    subMethod: SubMethod
    savePm: str


class PhoneNumber(TypedDict, total=False):
    number: str
    type: str


class RecipientDetails(TypedDict, total=False):
    firstName: str
    lastName: str
    address: str
    userTokenId: str
    middleName: str
    addressLine2: str
    accountNumber: str
    dateOfBirth: str
    countryCode: str
    ZIP: str
    stateCode: str
    city: str
    street: str
    phoneNumber: str
    email: str
    identificationTypeCode: str
    identificationValue: str
    paymentOption: PaymentOption
    zip: str


class RecurringAmount(TypedDict, total=False):
    fromAmount: Amount
    toAmount: Amount
    currency: str


class RecurringPeriod(TypedDict, total=False):
    day: str
    month: str
    year: str


class RequestAmountRange(TypedDict, total=False):
    fromAmount: Amount
    toAmount: Amount
    currency: str


class RequestDateRange(TypedDict, total=False):
    fromDate: str
    toDate: str


class ReservationDetails(TypedDict, total=False):
    passengerCount: int
    ticketNumber: str
    travelAgencyCode: str
    flightDateUTC: str
    issueDate: str
    pnrCode: str
    bookingSystemUniqueId: str
    computerizedReservationSystem: str
    documentType: str
    travelAgencyName: str
    travelAgencyInvoiceNumber: str
    travelAgencyPlanName: str
    restrictedTicketIndicator: str
    issuingCarrierCode: str
    isCardholderTraveling: str
    passengersCount: str
    infantsCount: str
    payerPassportId: str
    totalFare: Amount
    totalTaxes: Amount
    totalFee: Amount
    boardingFee: str
    ticketIssueAddress: str
    passengerDetails: list[PassengerDetail]
    flightLegDetails: list[FlightLegDetail]
    purchaseId: str
    customerServicePhone: str
    noShowIndicator: str
    extraCharges: str
    checkInDate: str
    checkOutDate: str
    propertyPhone: str
    lodgingName: str
    lodgingType: str
    totalAuthAmount: Amount
    rooms: Rooms
    segments: list[Segment]


class Rooms(TypedDict, total=False):
    rate: Amount
    nights: str


class Segment(TypedDict, total=False):
    departureDate: str


class SellerInfo(TypedDict, total=False):
    uniqueAccountIdentifierSeller: UniqueAccountIdentifierSeller
    subMerchantId: str
    subMerchantName: str
    subMerchantPostalCode: str
    productCategory: str
    productName: str
    accountRegistration_date: str
    accountLastModified: AccountLastModified
    sellerRating: str
    numberOfTrades: str
    volumeOfTrades: str


class SenderDetails(TypedDict, total=False):
    userTokenId: str
    paymentOption: PaymentOption
    deviceDetails: DeviceDetails
    billingAddress: BillingAddress
    userDetails: UserDetails
    relatedTransactionId: str


class ShippingAddress(TypedDict, total=False):
    firstName: str
    lastName: str
    address: str
    cell: str
    phone: str
    zip: str
    city: str
    country: str
    state: str
    email: str
    county: str
    addressLine2: str
    addressLine3: str
    salutation: str
    streetNumber: str
    companyName: str
    careOf: str


class ShippingTrackingDetails(TypedDict, total=False):
    shippingCarrierName: str
    trackingId: str
    trackingUrl: str
    addressType: str
    shippingType: str


class StartAfter(TypedDict, total=False):
    day: str
    month: str
    year: str


class StoredCredentials(TypedDict, total=False):
    storedCredentialsMode: str


class SubMerchant(TypedDict, total=False):
    countryCode: str
    city: str
    id: str
    address: str
    state: str
    phone: str


class SubMethod(TypedDict, total=False):
    subMethod: str
    referenceId: str
    email: str


class TaxItem(TypedDict, total=False):
    taxAmountIndicator: str
    taxAmount: Amount
    taxRate: str
    taxRateExponent: str
    taxTypeApplied: str
    taxTypeIdentifier: str


class ThreeD(TypedDict, total=False):
    v2AdditionalParams: V2AdditionalParams
    browserDetails: BrowserDetails
    notificationURL: str
    merchantURL: str
    version: str
    methodCompletionInd: str
    platformType: str
    externalMpi: ExternalMpi
    mpiExemptionRequestReason: str
    mpiChallengePreference: str
    externalRiskScore: str
    account: Account
    merchantUrl: str
    methodNotificationUrl: str
    notificationUrl: str


class UniqueAccountIdentifierClient(TypedDict, total=False):
    phone: str
    email: str
    other: str


class UniqueAccountIdentifierSeller(TypedDict, total=False):
    phone: str
    email: str
    other: str


class UrlDetails(TypedDict, total=False):
    successUrl: str
    failureUrl: str
    pendingUrl: str
    notificationUrl: str
    appReturnLink: str
    appUrl: str
    backUrl: str


class UserDetails(TypedDict, total=False):
    firstName: str
    lastName: str
    address: str
    zip: str
    city: str
    state: str
    birthdate: str
    phone: str
    country: str
    email: str
    county: str
    language: str
    dateOfBirth: str
    identification: str
    streetNumber: str
    locale: str
    cell: str
    middleName: str
    gender: str
    countryCode: str


class UserPaymentOption(TypedDict, total=False):
    userPaymentOptionId: str
    cardData: CardData


class UserRegistrationDateRange(TypedDict, total=False):
    fromDate: str
    toDate: str


class V2AdditionalParams(TypedDict, total=False):
    challengeWindowSize: str
    rebillExpiry: str
    rebillFrequency: str
    challengePreference: str
    deliveryEmail: str
    deliveryTimeFrame: str
    giftCardAmount: Amount
    giftCardCount: str
    giftCardCurrency: str
    preOrderDate: str
    preOrderPurchaseInd: str
    reorderItemsInd: str
    shipIndicator: str


# Not a class, because "from" is a Python keyword.
CountRange = TypedDict("CountRange", {"from": str, "to": str}, total=False)


# Requests


class _AccountCaptureRequestRequired(TypedDict):
    sessionToken: str


class AccountCaptureRequest(_AccountCaptureRequestRequired, ClientFields, total=False):
    """``/accountCapture``"""

    userTokenId: str
    paymentMethod: str
    currencyCode: str
    countryCode: str
    amount: Amount
    userDetails: UserDetails
    deviceDetails: DeviceDetails
    apmData: dict[str, Any]
    languageCode: str
    urlDetails: UrlDetails
    redirectUrl: str


class _AddBankAccountRequestRequired(TypedDict):
    sessionToken: str
    clientUniqueId: str
    userId: str
    bankAccount: BankAccount


class AddBankAccountRequest(_AddBankAccountRequestRequired, ClientFields, total=False):
    """``/addBankAccount``"""

    deviceDetails: DeviceDetails
    userDetails: UserDetails
    paymentOption: PaymentOption


class _AddUPOAPMRequestRequired(TypedDict):
    userTokenId: str
    paymentMethodName: str
    apmData: dict[str, Any]


class AddUPOAPMRequest(_AddUPOAPMRequestRequired, ClientFields, total=False):
    """``/addUPOAPM``"""

    billingAddress: BillingAddress


class _AddUPOCreditCardRequestRequired(TypedDict):
    userTokenId: str
    ccCardNumber: str
    ccExpMonth: str
    ccExpYear: str


class AddUPOCreditCardRequest(_AddUPOCreditCardRequestRequired, ClientFields, total=False):
    """``/addUPOCreditCard``"""

    externalSchemeDetails: ExternalSchemeDetails
    ccNameOnCard: str
    billingAddress: BillingAddress
    externalTokenProvider: ExternalTokenProvider
    customData: str


class _AddUPOCreditCardByTempTokenRequestRequired(TypedDict):
    sessionToken: str
    userTokenId: str
    ccTempToken: str


class AddUPOCreditCardByTempTokenRequest(_AddUPOCreditCardByTempTokenRequestRequired, ClientFields, total=False):
    """``/addUPOCreditCardByTempToken``"""

    billingAddress: BillingAddress


class _AddUPOCreditCardByTokenRequestRequired(TypedDict):
    userTokenId: str
    ccExpMonth: str
    ccExpYear: str
    ccNameOnCard: str
    ccToken: str
    brand: str
    uniqueCC: str
    bin: str
    last4Digits: str


class AddUPOCreditCardByTokenRequest(_AddUPOCreditCardByTokenRequestRequired, ClientFields, total=False):
    """``/addUPOCreditCardByToken``"""

    billingAddress: BillingAddress
    lastDepositUse: str
    lastDepositSuccess: str
    lastWithdrawalUse: str
    lastWithdrawalSuccess: str
    registrationDate: str
    expiryDate: str


class _Authorize3dRequestRequired(TypedDict):
    sessionToken: str
    currency: str
    amount: Amount
    paymentOption: PaymentOption
    relatedTransactionId: str


class Authorize3dRequest(_Authorize3dRequestRequired, ClientFields, total=False):
    """``/authorize3d``"""

    deviceDetails: DeviceDetails
    billingAddress: BillingAddress
    cardHolderNameVerification: CardHolderNameVerification
    userTokenId: str
    subMerchant: SubMerchant
    clientUniqueId: str
    userDetails: UserDetails
    shippingAddress: ShippingAddress
    merchantDetails: MerchantDetails
    urlDetails: UrlDetails
    items: Item | list[Item]
    customSiteName: str
    productId: str
    customData: str
    orderId: str
    addendums: Addendums


class _CancelSubscriptionRequestRequired(TypedDict):
    subscriptionId: str


class CancelSubscriptionRequest(_CancelSubscriptionRequestRequired, ClientFields, total=False):
    """``/cancelSubscription``"""


class _CardTokenizationRequestRequired(TypedDict):
    sessionToken: str
    cardData: CardData


class CardTokenizationRequest(_CardTokenizationRequestRequired, ClientFields, total=False):
    """``/cardTokenization``"""

    billingAddress: BillingAddress
    userTokenId: str
    deviceDetails: DeviceDetails


class _CreatePlanRequestRequired(TypedDict):
    name: str
    recurringAmount: Amount
    currency: str
    endAfter: EndAfter


class CreatePlanRequest(_CreatePlanRequestRequired, ClientFields, total=False):
    """``/createPlan``"""

    initialAmount: Amount
    description: str
    startАfter: str
    recurringPeriod: RecurringPeriod
    planStatus: str
    startAfter: StartAfter


class _CreateSubscriptionRequestRequired(TypedDict):
    planId: int | str
    userTokenId: str
    userPaymentOptionId: int | str
    endAfter: EndAfter


class CreateSubscriptionRequest(_CreateSubscriptionRequestRequired, ClientFields, total=False):
    """``/createSubscription``"""

    currency: str
    initialAmount: Amount
    recurringAmount: Amount
    startАfter: str
    recurringPeriod: RecurringPeriod
    initialTransactionId: str
    startAfter: StartAfter


class _CreateUserRequestRequired(TypedDict):
    userTokenId: str
    countryCode: str
    email: str


class CreateUserRequest(_CreateUserRequestRequired, ClientFields, total=False):
    """``/createUser``"""

    firstName: str
    lastName: str
    address: str
    state: str
    city: str
    zip: str
    phone: str
    locale: str
    dateOfBirth: str
    county: str


class _DeleteUPORequestRequired(TypedDict):
    userTokenId: str
    userPaymentOptionId: str


class DeleteUPORequest(_DeleteUPORequestRequired, ClientFields, total=False):
    """``/deleteUPO``"""


class _EditPlanRequestRequired(TypedDict):
    planId: int | str


class EditPlanRequest(_EditPlanRequestRequired, ClientFields, total=False):
    """``/editPlan``"""

    name: str
    description: str
    currency: str
    initialAmount: Amount
    recurringAmount: Amount
    startАfter: str
    recurringPeriod: str
    endAfter: str
    planStatus: str


class _EditSubscriptionRequestRequired(TypedDict):
    subscriptionId: int | str


class EditSubscriptionRequest(_EditSubscriptionRequestRequired, ClientFields, total=False):
    """``/editSubscription``"""

    userPaymentOptionId: int | str
    currency: str
    recurringAmount: Amount
    startАfter: str
    recurringPeriod: RecurringPeriod
    endAfter: EndAfter
    initialTransactionId: str
    userTokenId: str
    planId: str
    subscriptionStatus: str
    startAfter: StartAfter


class _EditUPOAPMRequestRequired(TypedDict):
    userTokenId: str
    userPaymentOptionId: str
    apmData: dict[str, Any]


class EditUPOAPMRequest(_EditUPOAPMRequestRequired, ClientFields, total=False):
    """``/editUPOAPM``"""

    billingAddress: BillingAddress


class _EditUPOCCRequestRequired(TypedDict):
    userTokenId: str
    userPaymentOptionId: str
    ccExpMonth: str
    ccExpYear: str
    ccNameOnCard: str


class EditUPOCCRequest(_EditUPOCCRequestRequired, ClientFields, total=False):
    """``/editUPOCC``"""

    billingAddress: BillingAddress


class _EnableUPORequestRequired(TypedDict):
    userTokenId: str
    userPaymentOptionId: str


class EnableUPORequest(_EnableUPORequestRequired, ClientFields, total=False):
    """``/enableUPO``"""


class _EnrollAccountRequestRequired(TypedDict):
    sessionToken: str
    clientUniqueId: str
    userId: str


class EnrollAccountRequest(_EnrollAccountRequestRequired, ClientFields, total=False):
    """``/enrollAccount``"""

    enrollmentAction: str
    enrollmentType: str
    deviceDetails: DeviceDetails
    userDetails: UserDetails
    billingAddress: BillingAddress
    previousIdentityVerificationRequestId: str
    previousIdentityVerifierRequestId: str
    bankAccount: BankAccount
    documentDetails: DocumentDetails
    urlDetails: UrlDetails
    paymentOption: PaymentOption
    governmentIds: list[GovernmentId]
    phoneNumbers: list[PhoneNumber]
    kbaResponses: list[KbaAnswer]


class _FundAccountRequestRequired(TypedDict):
    sessionToken: str
    clientUniqueId: str
    userId: str


class FundAccountRequest(_FundAccountRequestRequired, ClientFields, total=False):
    """``/fundAccount``"""

    deviceDetails: DeviceDetails
    userDetails: UserDetails
    urlDetails: UrlDetails
    paymentOption: PaymentOption


class _GetAccountDetailsRequestRequired(TypedDict):
    sessionToken: str
    clientUniqueId: str
    userId: str


class GetAccountDetailsRequest(_GetAccountDetailsRequestRequired, ClientFields, total=False):
    """``/getAccountDetails``"""

    deviceDetails: DeviceDetails
    userDetails: UserDetails
    paymentOption: PaymentOption


class _GetCardDetailsRequestRequired(TypedDict):
    sessionToken: str
    cardNumber: str


class GetCardDetailsRequest(_GetCardDetailsRequestRequired, ClientFields, total=False):
    """``/getCardDetails``"""

    clientUniqueId: str


class _GetDccDetailsRequestRequired(TypedDict):
    sessionToken: str
    clientUniqueId: str
    originalAmount: Amount
    originalCurrency: str


class GetDccDetailsRequest(_GetDccDetailsRequestRequired, ClientFields, total=False):
    """``/getDccDetails``"""

    cardNumber: str
    apm: str
    currency: str
    country: str


class _GetDocumentUrlRequestRequired(TypedDict):
    sessionToken: str
    clientUniqueId: str
    documentType: str


class GetDocumentUrlRequest(_GetDocumentUrlRequestRequired, ClientFields, total=False):
    """``/getDocumentUrl``"""

    userId: str
    paymentOption: PaymentOption


class _GetMcpRatesRequestRequired(TypedDict):
    sessionToken: str
    fromCurrency: str


class GetMcpRatesRequest(_GetMcpRatesRequestRequired, ClientFields, total=False):
    """``/getMcpRates``"""

    rateType: str
    clientUniqueId: str
    toCurrency: list[str]
    paymentMethod: str
    paymentMethods: list[str]


class _GetMerchantPaymentMethodsRequestRequired(TypedDict):
    sessionToken: str


class GetMerchantPaymentMethodsRequest(_GetMerchantPaymentMethodsRequestRequired, ClientFields, total=False):
    """``/getMerchantPaymentMethods``"""

    currencyCode: str
    countryCode: str
    languageCode: str
    type: str


class GetPayoutStatusRequest(ClientFields, total=False):
    """``/getPayoutStatus``"""


class GetPlansListRequest(ClientFields, total=False):
    """``/getPlansList``"""

    firstResult: str
    maxResult: str
    planIds: list[str]
    currency: str
    recurringPeriod: RecurringPeriod
    planStatus: str
    maxResults: str


class GetRegisteredGooglePayDomainsRequest(ClientFields, total=False):
    """``/getRegisteredGooglePayDomains``"""


class GetSessionTokenRequest(ClientFields, total=False):
    """``/getSessionToken``"""


class GetSubscriptionsListRequest(ClientFields, total=False):
    """``/getSubscriptionsList``"""

    firstResults: str
    maxResults: str
    subscriptionIds: list[str]
    subscriptionStatuses: list[str]
    planIds: list[str]
    userTokenId: str
    creationDate: CreationDate
    endDate: EndDate
    pmName: str
    recurringAmount: RecurringAmount
    recurringPeriod: RecurringPeriod
    firstResult: str


class GetTransactionDetailsRequest(ClientFields, total=False):
    """``/getTransactionDetails``"""

    clientUniqueId: str
    transactionId: str


class _GetUserDetailsRequestRequired(TypedDict):
    userTokenId: str


class GetUserDetailsRequest(_GetUserDetailsRequestRequired, ClientFields, total=False):
    """``/getUserDetails``"""


class _GetUserUPOsRequestRequired(TypedDict):
    userTokenId: str


class GetUserUPOsRequest(_GetUserUPOsRequestRequired, ClientFields, total=False):
    """``/getUserUPOs``"""

    isDepositSuccessful: str


class _GooglePayMerchantInfoJwtRequestRequired(TypedDict):
    merchantOrigin: str
    sessionToken: str


class GooglePayMerchantInfoJwtRequest(_GooglePayMerchantInfoJwtRequestRequired, ClientFields, total=False):
    """``/googlePayMerchantInfoJwt``"""


class _InitPaymentRequestRequired(TypedDict):
    sessionToken: str
    currency: str
    amount: Amount
    paymentOption: PaymentOption


class InitPaymentRequest(_InitPaymentRequestRequired, ClientFields, total=False):
    """``/initPayment``"""

    clientUniqueId: str
    deviceDetails: DeviceDetails
    userTokenId: str
    relatedTransactionId: str
    urlDetails: UrlDetails
    billingAddress: BillingAddress
    customData: str
    orderId: str
    transactionType: str


class OpenOrderRequest(ClientFields, total=False):
    """``/openOrder``"""

    clientUniqueId: str
    currency: str
    amount: Amount
    openAmount: OpenAmount
    externalSchemeDetails: ExternalSchemeDetails
    authenticationOnlyType: str
    userTokenId: str
    isRebilling: str
    companyDetails: CompanyDetails
    recipientDetails: RecipientDetails
    transactionType: str
    deviceDetails: DeviceDetails
    amountDetails: AmountDetails
    items: list[Item]
    subMerchant: SubMerchant
    dynamicDescriptor: DynamicDescriptor
    isMoto: str
    merchantDetails: MerchantDetails
    urlDetails: UrlDetails
    addendums: Addendums
    preventOverride: str
    currencyConversion: CurrencyConversion
    isPartialApproval: str | bool
    productId: str
    customData: str
    sessionCardDeclineLimit: str
    customSiteName: str
    billingAddress: BillingAddress
    userDetails: UserDetails
    shippingAddress: ShippingAddress
    paymentOption: PaymentOption
    cardHolderNameVerification: CardHolderNameVerification
    mcc: str


class _P2pPaymentRequestRequired(TypedDict):
    sessionToken: str
    currency: str
    amount: Amount
    senderDetails: SenderDetails


class P2pPaymentRequest(_P2pPaymentRequestRequired, ClientFields, total=False):
    """``/p2pPayment``"""

    recipientDetails: RecipientDetails
    customData: str
    urlDetails: UrlDetails
    clientUniqueId: str
    subMerchant: SubMerchant
    dynamicDescriptor: DynamicDescriptor


class _PaymentRequestRequired(TypedDict):
    sessionToken: str
    currency: str
    amount: Amount
    paymentOption: PaymentOption


class PaymentRequest(_PaymentRequestRequired, ClientFields, total=False):
    """``/payment``"""

    deviceDetails: DeviceDetails
    billingAddress: BillingAddress
    cardHolderNameVerification: CardHolderNameVerification
    relatedTransactionId: str
    externalSchemeDetails: ExternalSchemeDetails
    authenticationOnlyType: str
    userTokenId: str
    userDetails: UserDetails
    shippingAddress: ShippingAddress
    isRebilling: str
    rebillingType: str
    companyDetails: CompanyDetails
    recipientDetails: RecipientDetails
    serviceDueDate: str
    clientUniqueId: str
    channelCountryCode: str
    amountDetails: AmountDetails
    items: list[Item]
    subMerchant: SubMerchant
    dynamicDescriptor: DynamicDescriptor
    isMoto: str
    merchantDetails: MerchantDetails
    urlDetails: UrlDetails
    transactionType: str
    isPartialApproval: str | bool
    customSiteName: str
    productId: str
    customData: str
    orderId: str
    addendums: Addendums
    currencyConversion: CurrencyConversion
    paymentFlow: str
    redirectFlowUITheme: str
    digitalAssetType: str
    billingAnalysisEndDate: str
    mcc: str


class _PayoutRequestRequired(TypedDict):
    userTokenId: str
    clientUniqueId: str
    amount: Amount
    currency: str


class PayoutRequest(_PayoutRequestRequired, ClientFields, total=False):
    """``/payout``"""

    deviceDetails: DeviceDetails
    userPaymentOption: UserPaymentOption
    cardData: CardData
    externalToken: ExternalToken
    companyDetails: CompanyDetails
    userDetails: UserDetails
    channelCountryCode: str
    subMerchant: SubMerchant
    dynamicDescriptor: DynamicDescriptor
    merchantDetails: MerchantDetails
    currencyConversion: CurrencyConversion
    customData: str
    comment: str
    urlDetails: UrlDetails
    digitalAssetType: str


class _PreDisputeDecisionRequestRequired(TypedDict):
    alertDetails: AlertDetails
    decisionDetails: DecisionDetails


class PreDisputeDecisionRequest(_PreDisputeDecisionRequestRequired, ClientFields, total=False):
    """``/preDisputeDecision``"""


class _RefundTransactionRequestRequired(TypedDict):
    clientUniqueId: str
    amount: Amount
    currency: str
    relatedTransactionId: str


class RefundTransactionRequest(_RefundTransactionRequestRequired, ClientFields, total=False):
    """``/refundTransaction``"""

    subMerchant: SubMerchant
    isMoto: str
    authCode: str
    comment: str
    urlDetails: UrlDetails
    customSiteName: str
    productId: str
    customData: str
    digitalAssetType: str
    instantRefund: dict[str, Any]
    billingAnalysisEndDate: str
    paymentOption: PaymentOption
    userTokenId: str
    channelCountryCode: str
    companyDetails: CompanyDetails


class _RegisterGooglePayDomainsRequestRequired(TypedDict):
    domainNames: list[str]
    agreedToGooglePayTermsAndConditions: str | bool


class RegisterGooglePayDomainsRequest(_RegisterGooglePayDomainsRequestRequired, ClientFields, total=False):
    """``/registerGooglePayDomains``"""


class _SettleTransactionRequestRequired(TypedDict):
    clientUniqueId: str
    amount: Amount
    currency: str
    relatedTransactionId: str


class SettleTransactionRequest(_SettleTransactionRequestRequired, ClientFields, total=False):
    """``/settleTransaction``"""

    shippingTrackingDetails: ShippingTrackingDetails
    subMerchant: SubMerchant
    authCode: str
    comment: str
    urlDetails: UrlDetails
    addendums: Addendums
    customSiteName: str
    productId: str
    customData: str
    totalSettleCount: str
    billingAnalysisEndDate: str
    items: list[Item]
    descriptorMerchantName: str
    descriptorMerchantPhone: str


class _SuspendUPORequestRequired(TypedDict):
    userTokenId: str
    userPaymentOptionId: str


class SuspendUPORequest(_SuspendUPORequestRequired, ClientFields, total=False):
    """``/suspendUPO``"""


class _UnregisterGooglePayDomainsRequestRequired(TypedDict):
    domainNames: list[str]


class UnregisterGooglePayDomainsRequest(_UnregisterGooglePayDomainsRequestRequired, ClientFields, total=False):
    """``/unregisterGooglePayDomains``"""


class _UpdateOrderRequestRequired(TypedDict):
    sessionToken: str
    orderId: str
    clientUniqueId: str


class UpdateOrderRequest(_UpdateOrderRequestRequired, ClientFields, total=False):
    """``/updateOrder``"""

    userTokenId: str
    currency: str
    amount: Amount
    amountDetails: AmountDetails
    items: list[Item]
    deviceDetails: DeviceDetails
    dynamicDescriptor: DynamicDescriptor
    merchantDetails: MerchantDetails
    addendums: Addendums
    billingAddress: BillingAddress
    userDetails: UserDetails
    shippingAddress: ShippingAddress


class _UpdateUserRequestRequired(TypedDict):
    userTokenId: str


class UpdateUserRequest(_UpdateUserRequestRequired, ClientFields, total=False):
    """``/updateUser``"""

    firstName: str
    lastName: str
    address: str
    state: str
    city: str
    zip: str
    countryCode: str
    phone: str
    locale: str
    email: str
    dateOfBirth: str
    county: str


class _Verify3dRequestRequired(TypedDict):
    sessionToken: str
    currency: str
    amount: Amount
    paymentOption: PaymentOption
    relatedTransactionId: str


class Verify3dRequest(_Verify3dRequestRequired, ClientFields, total=False):
    """``/verify3d``"""

    deviceDetails: DeviceDetails
    billingAddress: BillingAddress
    userTokenId: str
    subMerchant: SubMerchant
    clientUniqueId: str


class _VoidTransactionRequestRequired(TypedDict):
    clientUniqueId: str
    relatedTransactionId: str


class VoidTransactionRequest(_VoidTransactionRequestRequired, ClientFields, total=False):
    """``/voidTransaction``"""

    amount: Amount
    currency: str
    digitalAssetType: str
    subMerchant: SubMerchant
    authCode: str
    comment: str
    urlDetails: UrlDetails
    customSiteName: str
    productId: str
    customData: str
    billingAnalysisEndDate: str


class _WithdrawalApproveRequestRequestRequired(TypedDict):
    wdRequestId: int | str
    merchantWDRequestId: str


class WithdrawalApproveRequestRequest(_WithdrawalApproveRequestRequestRequired, ClientFields, total=False):
    """``/withdrawal/approveRequest``"""

    userAccountId: str
    operatorName: str
    comment: str
    successUrl: str
    failUrl: str


class _WithdrawalCancelRequestRequestRequired(TypedDict):
    userTokenId: str
    wdRequestId: int | str
    merchantWDRequestId: str


class WithdrawalCancelRequestRequest(_WithdrawalCancelRequestRequestRequired, ClientFields, total=False):
    """``/withdrawal/cancelRequest``"""

    userAccountId: str


class _WithdrawalDeclineRequestRequestRequired(TypedDict):
    wdRequestId: int | str
    merchantWDRequestId: str


class WithdrawalDeclineRequestRequest(_WithdrawalDeclineRequestRequestRequired, ClientFields, total=False):
    """``/withdrawal/declineRequest``"""

    userAccountId: str
    operatorName: str
    comment: str


class _WithdrawalDeleteWithdrawalOrderRequestRequired(TypedDict):
    wdOrderId: int | str


class WithdrawalDeleteWithdrawalOrderRequest(
    _WithdrawalDeleteWithdrawalOrderRequestRequired, ClientFields, total=False
):
    """``/withdrawal/deleteWithdrawalOrder``"""

    merchantWDOrderId: str
    userAccountId: str
    triggerAutoSeal: str
    operatorName: str
    comment: str


class _WithdrawalGetCandidatesForRefundRequestRequired(TypedDict):
    wdRequestId: int | str


class WithdrawalGetCandidatesForRefundRequest(
    _WithdrawalGetCandidatesForRefundRequestRequired, ClientFields, total=False
):
    """``/withdrawal/getCandidatesForRefund``"""


class _WithdrawalGetNetDepositsRequestRequired(TypedDict):
    userTokenId: str
    currency: str
    userPMId: int | str


class WithdrawalGetNetDepositsRequest(_WithdrawalGetNetDepositsRequestRequired, ClientFields, total=False):
    """``/withdrawal/getNetDeposits``"""


class _WithdrawalGetOrderIdsRequestRequired(TypedDict):
    merchantUniqueId: str


class WithdrawalGetOrderIdsRequest(_WithdrawalGetOrderIdsRequestRequired, ClientFields, total=False):
    """``/withdrawal/getOrderIds``"""

    userTokenId: str
    userId: str
    wdOrderId: int | str
    wdRequestId: int | str
    gwTrxId: str
    apmTrxId: str
    merchantWDOrderId: str
    dateRange: DateRange
    merchantSiteIds: list[str]
    executionTimeRange: ExecutionTimeRange
    statusList: str | list[str]
    requestDateRange: RequestDateRange
    requestAmountRange: RequestAmountRange
    orderAmountRange: OrderAmountRange
    userRegistrationDateRange: UserRegistrationDateRange
    requestStatusList: list[str]
    requestPaymentMethod: str
    numOfPMsRange: CountRange
    netDepositRange: CountRange
    countryIsoList: str | list[str]
    sortField: str
    sortOrder: str
    paymentMethodsList: str | list[str]
    firstResult: str
    maxResults: str
    operatorName: str
    wdRequestOrderCountRange: CountRange


class _WithdrawalGetOrdersRequestRequired(TypedDict):
    merchantUniqueId: str


class WithdrawalGetOrdersRequest(_WithdrawalGetOrdersRequestRequired, ClientFields, total=False):
    """``/withdrawal/getOrders``"""

    userTokenId: str
    userId: str
    wdOrderId: int | str
    wdRequestId: int | str
    gwTrxId: str
    apmTrxId: str
    merchantWDOrderId: str
    dateRange: DateRange
    statusList: str | list[str]
    requestDateRange: RequestDateRange
    requestAmountRange: RequestAmountRange
    orderAmountRange: OrderAmountRange
    userRegistrationDateRange: UserRegistrationDateRange
    requestStatusList: list[str]
    requestPaymentMethod: str
    numOfPMsRange: CountRange
    netDepositRange: CountRange
    countryIsoList: str | list[str]
    sortField: str
    sortOrder: str
    paymentMethodsList: str | list[str]
    firstResult: str
    maxResults: str
    operatorName: str
    wdRequestOrderCountRange: CountRange
    merchantSiteIds: list[str]
    executionTimeRange: ExecutionTimeRange


class WithdrawalGetRequestsRequest(ClientFields, total=False):
    """``/withdrawal/getRequests``"""

    wdRequestId: int | str
    merchantWDRequestId: str
    merchantUniqueId: str
    wdRequestOrderCount: str
    userTokenId: str
    userId: str
    dateRange: DateRange
    statusList: str | list[str]
    stateList: str | list[str]
    paymentMethodsList: str | list[str]
    countryIsoList: str | list[str]
    amountRange: AmountRange
    userRegistrationDateRange: UserRegistrationDateRange
    sortField: str
    sortOrder: str
    firstResult: str
    maxResults: str
    operatorName: str
    wdRequestOrderCountRange: CountRange
    merchantSiteIds: list[str]


class _WithdrawalGetUserPaymentMethodNetDepositsRequestRequired(TypedDict):
    userTokenId: str
    currency: str
    userPMId: str


class WithdrawalGetUserPaymentMethodNetDepositsRequest(
    _WithdrawalGetUserPaymentMethodNetDepositsRequestRequired, ClientFields, total=False
):
    """``/withdrawal/getUserPaymentMethodNetDeposits``"""

    country: str


class _WithdrawalPlaceWithdrawalOrderRequestRequired(TypedDict):
    wdRequestId: int | str
    merchantWDRequestId: str
    userPMId: int | str


class WithdrawalPlaceWithdrawalOrderRequest(_WithdrawalPlaceWithdrawalOrderRequestRequired, ClientFields, total=False):
    """``/withdrawal/placeWithdrawalOrder``"""

    merchantUniqueId: str
    amount: Amount
    currency: str
    settlementType: str
    gwRelatedTransactionId: int | str
    merchantWDOrderId: str
    userAccountId: str
    operatorName: str
    comment: str
    successUrl: str
    failUrl: str


class _WithdrawalSealRequestRequestRequired(TypedDict):
    wdRequestId: int | str
    merchantWDRequestId: str


class WithdrawalSealRequestRequest(_WithdrawalSealRequestRequestRequired, ClientFields, total=False):
    """``/withdrawal/sealRequest``"""

    userAccountId: str
    operatorName: str
    comment: str


class _WithdrawalSettleOrdersInBatchRequestRequired(TypedDict):
    wdOrderIds: list[str]


class WithdrawalSettleOrdersInBatchRequest(_WithdrawalSettleOrdersInBatchRequestRequired, ClientFields, total=False):
    """``/withdrawal/settleOrdersInBatch``"""

    operatorName: str
    comment: str


class _WithdrawalSettleWithdrawalOrderRequestRequired(TypedDict):
    wdOrderId: int | str


class WithdrawalSettleWithdrawalOrderRequest(
    _WithdrawalSettleWithdrawalOrderRequestRequired, ClientFields, total=False
):
    """``/withdrawal/settleWithdrawalOrder``"""

    merchantWDOrderId: str
    userAccountId: str
    triggerAutoSeal: str
    operatorName: str
    comment: str


class _WithdrawalSubmitRequestRequestRequired(TypedDict):
    userTokenId: str
    userPMId: int | str
    amount: Amount
    currency: str
    merchantWDRequestId: str
    merchantUniqueId: str


class WithdrawalSubmitRequestRequest(_WithdrawalSubmitRequestRequestRequired, ClientFields, total=False):
    """``/withdrawal/submitRequest``"""

    deviceDetails: DeviceDetails
    userId: str
    userDetails: UserDetails
    userAccountId: str
    customSiteName: str
    successUrl: str
    failUrl: str
    customField1: str
    customField2: str
    customField3: str
    customField4: str
    customField5: str
    customField6: str
    customField7: str
    customField8: str
    customField9: str
    customField10: str
    customField11: str
    customField12: str
    customField13: str
    customField14: str
    customField15: str


class _WithdrawalUpdateNetDepositValueRequestRequired(TypedDict):
    userTokenId: str
    userPMId: int | str
    amount: Amount
    movementType: str
    currency: str


class WithdrawalUpdateNetDepositValueRequest(
    _WithdrawalUpdateNetDepositValueRequestRequired, ClientFields, total=False
):
    """``/withdrawal/updateNetDepositValue``"""


class _WithdrawalUpdateOrdersDetailsRequestRequired(TypedDict):
    wdOrderIds: list[str]
    details: Detail | list[Detail]


class WithdrawalUpdateOrdersDetailsRequest(_WithdrawalUpdateOrdersDetailsRequestRequired, ClientFields, total=False):
    """``/withdrawal/updateOrdersDetails``"""

    operatorName: str


# Parts of responses


class AlertDetailsResult(TypedDict, total=False):
    correlationId: str
    alertReceivedDate: str


class ApmResult(TypedDict, total=False):
    paymentMethod: str


class BankAccountResult(TypedDict, total=False):
    accountNumber: str
    routingNumber: str
    bankName: str


class BillingAddressResult(TypedDict, total=False):
    firstName: str
    lastName: str
    address: str
    cell: str
    phone: str
    zip: str
    city: str
    country: str
    state: str
    email: str
    county: str
    countryCode: str


class CaptionResult(TypedDict, total=False):
    language: str
    message: str


class CardDataResult(TypedDict, total=False):
    acquirerId: str
    visaDirect: str


class CardHolderNameVerificationResult(TypedDict, total=False):
    nameVerificationRequestResult: str
    nameVerificationResult: str
    firstNameVerificationResult: str
    middleNameVerificationResult: str
    lastNameVerificationResult: str


class CardResult(TypedDict, total=False):
    bin: str
    last4Digits: str
    ccCardNumber: str
    ccExpMonth: str
    ccExpYear: str
    cvv2Reply: str
    avsCode: str
    acquirerId: str
    cardType: str
    cardBrand: str
    threeD: ThreeDResult
    uniqueCC: str
    cardHolderName: str
    issuerBankName: str
    issuingCountry: str
    isPrepaid: str
    issuerCountry: str
    ccTempToken: str
    processedBrand: str


class CurrencyConversionResult(TypedDict, total=False):
    convertedCurrency: str
    convertedAmount: str
    originalAmount: str
    originalCurrencyCode: str
    rate: str
    markup: MarkupResult


class CurrencyRateResult(TypedDict, total=False):
    rate: str
    currency: str


class DecisionDetailsResult(TypedDict, total=False):
    decisionDescription: str
    refundIndicator: str


class DeviceDetailsResult(TypedDict, total=False):
    deviceName: str
    deviceOS: str
    deviceType: str
    ipAddress: str


class DomainResult(TypedDict, total=False):
    domainName: str
    status: str
    errCode: int | str
    reason: str


class EndAfterResult(TypedDict, total=False):
    month: str
    year: str
    day: str


class FieldResult(TypedDict, total=False):
    name: str
    regex: str
    type: str
    validationMessage: list[ValidationMessageResult]
    caption: list[CaptionResult]
    listValues: list[ListValueResult]
    keyboardMobileType: str
    validationmessage: list[ValidationMessageResult]


class FraudDetailsResult(TypedDict, total=False):
    finalDecision: str
    recommendations: str
    system: list[SystemResult]
    fraudScore: str
    score: str


class ListValueResult(TypedDict, total=False):
    code: str
    caption: str
    mandatoryFields: list[str]


class MarkupResult(TypedDict, total=False):
    markup: str
    markupAmount: str
    amountWithoutMarkup: str
    markupAmountUSD: str


class MerchantDetailsResult(TypedDict, total=False):
    customField1: str
    customField15: str
    customField2: str
    customField3: str
    customField4: str
    customField5: str
    customField6: str
    customField7: str
    customField8: str
    customField9: str
    customField10: str
    customField11: str
    customField12: str
    customField13: str
    customField14: str


class MerchantInfoResult(TypedDict, total=False):
    merchantId: str
    merchantOrigin: str
    merchantName: str
    authJwt: str


class NetDepositsResult(TypedDict, total=False):
    amount: str
    currency: str
    userPMId: str
    pmDisplayName: str
    pmName: str
    pmIssuer: str


class OrdersResult(TypedDict, total=False):
    withdrawalOrder: WithdrawalOrderResult


class PartialApprovalDetailsResult(TypedDict, total=False):
    isPartialApproval: str
    requestedAmount: str
    requestedCurrency: str
    processedAmount: str
    processedCurrency: str


class PartialApprovalResult(TypedDict, total=False):
    requestedAmount: str
    requestedCurrency: str
    processedAmount: str
    processedCurrency: str


class PaymentMethodDisplayNameResult(TypedDict, total=False):
    language: str
    message: str


class PaymentMethodResult(TypedDict, total=False):
    paymentMethod: str
    paymentMethodDisplayName: list[PaymentMethodDisplayNameResult]
    blockedCards: list[str]
    isDirect: str
    logoURL: str
    fields: list[FieldResult]
    mandatoryFields: list[Any]
    countries: list[str]
    currencies: list[str]
    userPaymentOptionId: int | str
    cardSource: str
    paymentMethodName: str
    upoName: str
    upoRegistrationDate: str
    upoRegistrationTime: str
    upoStatus: str
    expiryDate: str
    billingAddress: BillingAddressResult
    upoData: dict[str, Any]
    openInExternalBrowser: str
    cccId: int
    depositSuccess: str
    userTokenId: str
    withdrawSuccess: str


class PaymentOptionResult(TypedDict, total=False):
    card: CardResult
    redirectUrl: str
    userPaymentOptionId: str
    paymentAccountReference: str
    alternativePaymentMethod: dict[str, Any]


class PlanResult(TypedDict, total=False):
    recurringAmount: str
    startAfter: StartAfterResult
    recurringPeriod: RecurringPeriodResult
    merchantId: str
    initialAmount: str
    name: str
    description: str
    planStatus: str
    planId: int
    currency: str
    endAfter: EndAfterResult


class PreDisputeErrorResult(TypedDict, total=False):
    code: int
    reason: str


class PreDisputeResult(TypedDict, total=False):
    status: str
    errors: PreDisputeErrorResult


class ProductDetailsResult(TypedDict, total=False):
    productId: str


class RateResult(TypedDict, total=False):
    paymentMethod: str
    currency: str
    rate: str
    ratesByCurrencies: list[CurrencyRateResult]


class RecipientPayoutDetailsResult(TypedDict, total=False):
    cardData: CardDataResult
    transactionStatus: str
    gwErrorCode: int
    gwErrorReason: str
    gwExtendedErrorCode: int
    transactionId: str
    externalTransactionId: str
    userTokenId: str
    userPaymentOptionId: str


class RecurringPeriodResult(TypedDict, total=False):
    month: str
    year: str
    day: str


class RefundCandidateResult(TypedDict, total=False):
    gwRelatedTransactionId: str
    pmIssuer: str
    pmName: str
    pmDisplayName: str
    amount: str
    remainingAmount: str
    userPMId: str
    currency: str
    transactionDate: str
    email: str
    acquirereBankName: str
    convertedAmount: str
    convertedCurrency: str
    merchantSiteId: str


class RuleResult(TypedDict, total=False):
    ruleId: str
    ruleDescription: str


class SenderDetailsResult(TypedDict, total=False):
    payment: SenderPaymentResult
    voidTransaction: SenderVoidResult


class SenderPaymentResult(TypedDict, total=False):
    userTokenId: str
    paymentOption: PaymentOptionResult
    transactionStatus: str
    gwErrorCode: int
    gwErrorReason: str
    gwExtendedErrorCode: int
    transactionType: str
    transactionId: str
    externalTransactionId: str
    authCode: str
    customData: str
    fraudDetails: FraudDetailsResult
    partialApproval: PartialApprovalResult
    issuerDeclineCode: str
    issuerDeclineReason: str
    externalSchemeTransactionId: str


class SenderVoidResult(TypedDict, total=False):
    transactionStatus: str
    gwErrorCode: int
    gwErrorReason: str
    gwExtendedErrorCode: int
    transactionType: str
    transactionId: str
    externalTransactionId: str
    authCode: str
    customData: str


class StartAfterResult(TypedDict, total=False):
    month: str
    year: str
    day: str


class SubscriptionResult(TypedDict, total=False):
    merchantSiteId: str
    recurringAmount: str
    currency: str
    startAfter: StartAfterResult
    recurringPeriod: RecurringPeriodResult
    endAfter: EndAfterResult
    userTokenId: str
    planId: str
    userPaymentOptionId: str
    planName: str
    subscriptionId: int
    subscriptionStatus: str
    createDate: str
    updateDate: str
    endDate: str


class SystemResult(TypedDict, total=False):
    systemId: str
    systemName: str
    decision: str
    rules: list[RuleResult]


class ThreeDResult(TypedDict, total=False):
    acsUrl: str
    acsChallengeMandate: str
    cReq: str
    threeDFlow: str
    externalTransactionId: str
    transactionId: str
    threeDReasonId: str
    threeDReason: str
    challengePreferenceReason: str
    challengeCancelReasonId: str
    challengeCancelReason: str
    isLiabilityOnIssuer: str
    isExemptionRequestInAuthentication: str
    flow: str
    acquirerDecision: str
    decisionReason: str
    result: str
    whiteListStatus: str
    cavv: str
    eci: str
    authenticationType: str
    cardHolderInfoText: str
    termUrl: str
    acsChallengeMandated: str
    version: str
    acsTransId: str
    dsTransID: str
    exemptionRequest: str
    methodUrl: str
    v2supported: str
    serverTransId: str
    methodPayload: str
    directoryServerId: str
    directoryServerPublicKey: str
    sdk: dict[str, Any]
    acsTransID: str
    xid: str


class TransactionDetailsResult(TypedDict, total=False):
    date: str
    originalTransactionDate: str
    transactionStatus: str
    transactionType: str
    authCode: str
    clientUniqueId: str
    customData: str
    credited: str
    transactionId: str
    relatedTransactionId: str
    creditType: str
    acquiringBankName: str
    isVoided: int
    gwErrorCode: int
    gwExtendedErrorCode: str
    gwErrorReason: str


class UpdatedOrderResult(TypedDict, total=False):
    wdOrderId: int | str
    operationStatus: str
    errorCode: int
    operationReason: str


class UserDetailsResult(TypedDict, total=False):
    userTokenId: str
    firstName: str
    lastName: str
    address: str
    phone: str
    zip: str
    city: str
    countryCode: str
    state: str
    email: str
    birthdate: str
    userId: int | str
    county: str
    locale: str
    depositSuccess: str
    disableAutoConvert: str


class UserPaymentMethodsResult(TypedDict, total=False):
    pmName: str
    pmIssuer: str
    userId: str
    pmDisplayName: str
    upoStatus: str


class UserPaymentOptionResult(TypedDict, total=False):
    userPaymentOptionId: str


class ValidationMessageResult(TypedDict, total=False):
    language: str
    message: str


class VerificationQuestionResult(TypedDict, total=False):
    prompt: str
    questionId: str
    questionType: str
    answers: list[Any]


class WithdrawalOrderResult(TypedDict, total=False):
    wdOrderId: str
    merchantWDOrderId: str
    userPMId: str
    pmName: str
    pmIssuer: str
    pmDisplayName: str
    amount: str
    currency: str
    settlementType: str
    gwRelatedTransactionId: str
    wdOrderStatus: str
    gwTrxId: str
    errorCode: str
    extendedErrorCode: str
    reasonCode: str
    apmTrxId: str
    apmErrorDetails: str
    apmErrorCode: str
    operatorName: str
    numOfPM: str
    netDepositAmount: str
    comment: str
    creationDate: str
    lastModifiedDate: str
    gwReason: str
    gwStatus: str
    merchantUniqueId: str
    feeAmount: str
    executionTime: str
    userPMData: str
    withdrawalRequest: WithdrawalRequestResult


class WithdrawalOrdersResult(TypedDict, total=False):
    wdOrderId: str
    merchantWDOrderId: str
    pmName: str
    pmIssuer: str
    pmDisplayName: str
    amount: str
    currency: str
    settlementType: str
    gwRelatedTransactionId: str
    wdOrderStatus: str
    gwTrxId: str
    errorCode: str
    extendedErrorCode: str
    reasonCode: str
    apmTrxId: str
    apmErrorDetails: str
    apmErrorCode: str
    operatorName: str
    comment: str
    creationDate: str
    lastModifiedDate: str
    userPMId: str
    numOfPMs: str
    netDepositAmount: str
    gwReason: str
    gwStatus: str
    merchantUniqueId: str
    executionTime: str
    userPMData: str


class WithdrawalRequestResult(TypedDict, total=False):
    userTokenId: str
    userId: str
    userDetails: UserDetailsResult
    wdRequestId: str
    merchantWDRequestId: str
    userPMId: str
    requestedAmount: str
    requestedCurrency: str
    state: str
    wdRequestStatus: str
    creationDate: str
    lastModifiedDate: str
    dueDate: str
    wdRequestOrderCount: str
    pmName: str
    pmIssuer: str
    pmDisplayName: str
    approvedAmount: str
    merchantUniqueId: str
    feeAmount: str
    withdrawalOrders: WithdrawalOrdersResult


# Responses


class AddBankAccountResponse(TypedDict, total=False):
    """``/addBankAccount``"""

    sessionToken: str
    merchantId: str
    merchantSiteId: str
    clientUniqueId: str
    clientRequestId: str
    internalRequestId: int
    userId: str
    status: str
    errCode: int
    reason: str
    paymentMethodErrorCode: int
    paymentMethodErrorReason: str
    bankAccount: BankAccountResult
    version: str


class AddUPOAPMResponse(TypedDict, total=False):
    """``/addUPOAPM``"""

    merchantId: str
    merchantSiteId: str
    internalRequestId: int
    clientRequestId: str
    userPaymentOptionId: str
    status: str
    errCode: int
    reason: str
    version: str


class AddUPOCreditCardResponse(TypedDict, total=False):
    """``/addUPOCreditCard``"""

    merchantId: str
    merchantSiteId: str
    internalRequestId: int
    clientRequestId: str
    status: str
    errCode: int
    reason: str
    version: str
    userPaymentOptionId: int | str
    cardType: str
    ccToken: str
    brand: str
    uniqueCC: str
    bin: str
    last4Digits: str
    billingAddress: BillingAddressResult


class AddUPOCreditCardByTempTokenResponse(TypedDict, total=False):
    """``/addUPOCreditCardByTempToken``"""

    sessionToken: str
    merchantId: str
    merchantSiteId: str
    internalRequestId: int
    clientRequestId: str
    userPaymentOptionId: int | str
    status: str
    errCode: int
    reason: str
    version: str
    SessionToken: str
    userTokenId: str


class AddUPOCreditCardByTokenResponse(TypedDict, total=False):
    """``/addUPOCreditCardByToken``"""

    merchantId: str
    merchantSiteId: str
    internalRequestId: int
    clientRequestId: str
    userPaymentOptionId: int | str
    status: str
    errCode: int
    reason: str
    version: str


class Authorize3dResponse(TypedDict, total=False):
    """``/authorize3d``"""

    sessionToken: str
    merchantId: str
    merchantSiteId: str
    userTokenId: str
    clientUniqueId: str
    internalRequestId: int
    status: str
    transactionStatus: str
    paymentOption: PaymentOptionResult
    merchantDetails: MerchantDetailsResult
    errCode: int
    reason: str
    gwErrorCode: int
    gwErrorReason: str
    gwExtendedErrorCode: int
    version: str
    externalTransactionId: str
    transactionId: str
    authCode: str
    partialApprovalDetails: PartialApprovalDetailsResult
    transactionType: str
    customData: str
    fraudDetails: FraudDetailsResult
    orderId: str
    clientRequestId: str
    processedBrand: str
    cardHolderNameVerification: CardHolderNameVerificationResult
    externalSchemeTransactionId: str
    issuerDeclineCode: str
    issuerDeclineReason: str
    merchantAdviceCode: str


class CardTokenizationResponse(TypedDict, total=False):
    """``/cardTokenization``"""

    sessionToken: str
    internalRequestId: int
    status: str
    errCode: int
    reason: str
    version: str
    ccTempToken: str
    isVerified: str | bool
    paymentAccountReference: str
    uniqueCC: str
    cardType: str
    issuerCountry: str


class CreatePlanResponse(TypedDict, total=False):
    """``/createPlan``"""

    planId: int
    status: str


class CreateSubscriptionResponse(TypedDict, total=False):
    """``/createSubscription``"""

    subscriptionId: str
    status: str


class CreateUserResponse(TypedDict, total=False):
    """``/createUser``"""

    merchantId: str
    merchantSiteId: str
    internalRequestId: int
    clientRequestId: str
    status: str
    errCode: int
    reason: str
    version: str
    userId: int | str


class DeleteUPOResponse(TypedDict, total=False):
    """``/deleteUPO``"""

    merchantId: str
    merchantSiteId: str
    internalRequestId: int
    clientRequestId: str
    status: str
    errCode: int
    reason: str
    version: str


class EditUPOAPMResponse(TypedDict, total=False):
    """``/editUPOAPM``"""

    merchantId: str
    merchantSiteId: str
    internalRequestId: int
    clientRequestId: str
    status: str
    errCode: int
    reason: str
    version: str


class EditUPOCCResponse(TypedDict, total=False):
    """``/editUPOCC``"""

    merchantId: str
    merchantSiteId: str
    internalRequestId: int
    clientRequestId: str
    status: str
    errCode: int
    reason: str
    version: str


class EnableUPOResponse(TypedDict, total=False):
    """``/enableUPO``"""

    merchantId: str
    merchantSiteId: str
    internalRequestId: int
    clientRequestId: str
    status: str
    errCode: int
    reason: str
    version: str


class EnrollAccountResponse(TypedDict, total=False):
    """``/enrollAccount``"""

    sessionToken: str
    merchantId: str
    merchantSiteId: str
    clientUniqueId: str
    clientRequestId: str
    internalRequestId: int
    userId: str
    redirectURL: str
    status: str
    errCode: int
    reason: str
    paymentMethodErrorCode: int
    paymentMethodErrorReason: str
    version: str
    accountNumber: str
    accountBalance: str
    accountLimit: str
    currency: str
    externalTransactionId: str
    authCode: str
    identityVerificationRequestId: str
    IdentityVerifierRequestId: str
    verificationQuestions: list[VerificationQuestionResult]
    redirectUrl: str
    identityVerifierRequestId: str


class FundAccountResponse(TypedDict, total=False):
    """``/fundAccount``"""

    sessionToken: str
    merchantId: str
    merchantSiteId: str
    clientUniqueId: str
    clientRequestId: str
    internalRequestId: int
    userId: str
    redirectUrl: str
    status: str
    errCode: int
    reason: str
    paymentMethodErrorCode: int
    paymentMethodErrorReason: str
    version: str


class GetAccountDetailsResponse(TypedDict, total=False):
    """``/getAccountDetails``"""

    sessionToken: str
    merchantId: str
    merchantSiteId: str
    clientUniqueId: str
    clientRequestId: str
    internalRequestId: int
    userId: str
    accountBalance: str
    currency: str
    status: str
    errCode: int
    reason: str
    paymentMethodErrorCode: int
    paymentMethodErrorReason: str
    version: str
    accountLimit: str
    externalTransactionId: str
    authCode: str


class GetCardDetailsResponse(TypedDict, total=False):
    """``/getCardDetails``"""

    sessionToken: str
    clientRequestId: str
    clientUniqueId: str
    brand: str
    secondaryBrand: str
    cardType: str
    program: str
    cardProduct: str
    visaDirectSupport: str
    mastercardSendSupport: str
    dccAllowed: str | bool
    issuerCountry: str
    currency: str
    internalRequestId: int
    version: str
    merchantId: str
    merchantSiteId: str
    errCode: int
    status: str
    isPrepaid: str | bool
    issuerBankName: str
    reason: str
    isNotReloadableCard: bool


class GetDccDetailsResponse(TypedDict, total=False):
    """``/getDccDetails``"""

    sessionToken: str
    merchantId: str
    merchantSiteId: str
    internalRequestId: int
    clientRequestId: str
    clientUniqueId: str
    rateValueWithMarkup: str
    markUpValue: str
    dccFullSupport: str | bool
    amount: str
    currency: str
    originalAmount: str
    originalCurrency: str
    status: str
    errCode: int
    reason: str
    version: str
    rateValueWithMarkUp: str


class GetDocumentUrlResponse(TypedDict, total=False):
    """``/getDocumentUrl``"""

    sessionToken: str
    merchantId: str
    merchantSiteId: str
    clientUniqueId: str
    clientRequestId: str
    internalRequestId: int
    userId: str
    documentUrl: str
    status: str
    errCode: int
    reason: str
    version: str


class GetMcpRatesResponse(TypedDict, total=False):
    """``/getMcpRates``"""

    sessionToken: str
    merchantId: str
    merchantSiteId: str
    internalRequestId: int
    clientRequestId: str
    clientUniqueId: str
    mcpTimeStamp: str
    apm: ApmResult
    rates: RateResult | list[RateResult]
    status: str
    errCode: int
    reason: str
    version: str
    mcpTimestamp: str


class GetMerchantPaymentMethodsResponse(TypedDict, total=False):
    """``/getMerchantPaymentMethods``"""

    sessionToken: str
    merchantId: str
    merchantSiteId: str
    clientRequestId: str
    internalRequestID: int
    paymentMethods: list[PaymentMethodResult]
    type: str
    status: str
    errCode: int | str
    reason: str
    version: str
    dualBrandConfig: list[Any]
    internalRequestId: int | str


class GetPaymentStatusResponse(TypedDict, total=False):
    """``/getPaymentStatus``"""

    sessionToken: str
    version: str
    status: str
    transactionStatus: str
    amount: str
    currency: str
    userPaymentOption: UserPaymentOptionResult
    customData: str
    clientUniqueId: str
    gwExtendedErrorCode: int
    gwErrorCode: int
    gwErrorReason: str
    paymentMethodErrorCode: int
    paymentMethodErrorReason: str
    authCode: str
    merchantSiteId: str
    transactionType: str
    userTokenId: str
    transactionId: str
    errCode: int
    reason: str
    paymentOption: PaymentOptionResult
    clientRequestId: str
    card: CardResult
    internalRequestId: int
    issuerDeclineCode: str
    issuerDeclineReason: str


class GetPayoutStatusResponse(TypedDict, total=False):
    """``/getPayoutStatus``"""

    version: str
    status: str
    transactionStatus: str
    amount: str
    currency: str
    userPaymentOption: UserPaymentOptionResult
    gwExtendedErrorCode: int
    gwErrorCode: int
    gwErrorReason: str
    merchantSiteId: str
    merchantId: str
    userTokenId: str
    transactionId: str
    errCode: int
    reason: str
    clientRequestId: str
    internalRequestId: int
    userPaymentOptionId: str


class GetPlansListResponse(TypedDict, total=False):
    """``/getPlansList``"""

    total: int
    plans: list[PlanResult]
    status: str


class GetRegisteredGooglePayDomainsResponse(TypedDict, total=False):
    """``/getRegisteredGooglePayDomains``"""

    internalRequestId: int
    status: str
    errCode: int
    reason: str
    version: str
    domainNames: list[str]
    merchantId: str
    merchantSiteId: str
    clientRequestId: str
    domains: list[str]
    merchantName: str


class GetSessionTokenResponse(TypedDict, total=False):
    """``/getSessionToken``"""

    sessionToken: str
    merchantId: str
    merchantSiteId: str
    internalRequestId: int
    status: str
    errCode: int
    reason: str
    version: str
    clientRequestId: str


class GetSubscriptionsListResponse(TypedDict, total=False):
    """``/getSubscriptionsList``"""

    status: str
    subscriptions: list[SubscriptionResult]
    total: int


class GetTransactionDetailsResponse(TypedDict, total=False):
    """``/getTransactionDetails``"""

    userDetails: UserDetailsResult
    deviceDetails: DeviceDetailsResult
    currencyConversion: CurrencyConversionResult
    isCurrencyConverted: str
    transactionDetails: TransactionDetailsResult
    paymentOption: PaymentOptionResult
    partialApproval: PartialApprovalResult
    productDetails: ProductDetailsResult
    fraudDetails: FraudDetailsResult
    internalRequestId: int
    status: str
    errCode: int
    merchantId: str
    merchantSiteId: str
    version: str


class GetUserDetailsResponse(TypedDict, total=False):
    """``/getUserDetails``"""

    merchantId: str
    merchantSiteId: str
    internalRequestId: int
    clientRequestId: str
    userDetails: UserDetailsResult
    status: str
    errCode: int
    reason: str
    version: str
    merchantsiteId: str


class GetUserUPOsResponse(TypedDict, total=False):
    """``/getUserUPOs``"""

    merchantId: str
    merchantSiteId: str
    internalRequestId: int
    clientRequestId: str
    status: str
    errCode: int
    reason: str
    version: str
    paymentMethods: list[PaymentMethodResult]
    issuerCountry: str


class GooglePayMerchantInfoJwtResponse(TypedDict, total=False):
    """``/googlePayMerchantInfoJwt``"""

    merchantId: str
    merchantOrigin: str
    merchantName: str
    authJwt: str
    status: str
    merchantInfo: MerchantInfoResult


class InitPaymentResponse(TypedDict, total=False):
    """``/initPayment``"""

    sessionToken: str
    merchantId: str
    merchantSiteId: str
    userTokenId: str
    clientUniqueId: str
    internalRequestId: int
    transactionId: str
    transactionType: str
    status: str
    transactionStatus: str
    errCode: int
    reason: str
    gwErrorCode: int
    gwErrorReason: str
    gwExtendedErrorCode: int
    version: str
    paymentOption: PaymentOptionResult
    cardType: str
    issuerCountry: str
    orderId: str
    clientRequestId: str
    cardAuthMethod: str
    processedBrand: str
    customData: str


class OpenOrderResponse(TypedDict, total=False):
    """``/openOrder``"""

    sessionToken: str
    merchantId: str
    merchantSiteId: str
    userTokenId: str
    clientUniqueId: str
    internalRequestId: int
    merchantDetails: MerchantDetailsResult
    status: str
    errCode: int
    reason: str
    version: str
    orderId: int | str
    clientRequestId: str
    partialApproval: PartialApprovalResult


class P2pPaymentResponse(TypedDict, total=False):
    """``/p2pPayment``"""

    recipientPayoutDetails: RecipientPayoutDetailsResult
    sessionToken: str
    orderId: str
    merchantId: str
    merchantSiteId: str
    clientUniqueId: str
    clientRequestId: str
    internalRequestId: int
    status: str
    errCode: int
    reason: str
    operationStatus: str
    version: str
    senderDetails: SenderDetailsResult


class PaymentResponse(TypedDict, total=False):
    """``/payment``"""

    sessionToken: str
    merchantId: str
    merchantSiteId: str
    userTokenId: str
    clientUniqueId: str
    internalRequestId: int
    status: str
    transactionStatus: str
    partialApproval: PartialApprovalResult
    paymentOption: PaymentOptionResult
    merchantDetails: MerchantDetailsResult
    errCode: int
    reason: str
    gwErrorCode: int
    gwErrorReason: str
    gwExtendedErrorCode: int
    version: str
    externalTransactionId: str
    transactionId: str
    transactionLinkId: str
    authCode: str
    transactionType: str
    customData: str
    fraudDetails: FraudDetailsResult
    orderId: str
    clientRequestId: str
    paymentAccountReference: str
    additionalTransactionBankId: str
    isAFT: str
    isAFTOverridden: str
    merchantAdviceCode: str
    processedBrand: str
    cardHolderNameVerification: CardHolderNameVerificationResult
    externalSchemeTransactionId: str
    issuerDeclineCode: str
    issuerDeclineReason: str


class PayoutResponse(TypedDict, total=False):
    """``/payout``"""

    merchantId: str
    merchantSiteId: str
    userTokenId: str
    clientUniqueId: str
    internalRequestId: int
    transactionId: str
    externalTransactionId: str
    status: str
    transactionStatus: str
    merchantDetails: MerchantDetailsResult
    userPaymentOptionId: str
    errCode: int
    reason: str
    paymentMethodErrorCode: int
    paymentMethodErrorReason: str
    gwErrorCode: int
    gwErrorReason: str
    gwExtendedErrorCode: int
    version: str
    clientRequestId: str
    additionalTransactionBankId: str
    merchantAdviceCode: str


class PreDisputeDecisionResponse(TypedDict, total=False):
    """``/preDisputeDecision``"""

    internalRequestId: int
    status: str
    errCode: int
    reason: str
    version: str
    alertDetails: AlertDetailsResult
    decisionDetails: DecisionDetailsResult
    result: PreDisputeResult


class RefundTransactionResponse(TypedDict, total=False):
    """``/refundTransaction``"""

    merchantId: str
    merchantSiteId: str
    internalRequestId: int
    transactionId: str
    externalTransactionId: str
    status: str
    transactionStatus: str
    authCode: str
    errCode: int
    reason: str
    paymentMethodErrorCode: int
    paymentMethodErrorReason: str
    gwErrorCode: int
    gwErrorReason: str
    gwExtendedErrorCode: int
    customData: str
    version: str
    clientRequestId: str
    userPaymentOptionId: str
    userTokenId: str
    isAFT: str
    merchantAdviceCode: str
    processedBrand: str
    IsInstantRefundSuccessful: str | bool
    errReason: str
    cardHolderNameVerification: CardHolderNameVerificationResult
    paymentAccountReference: str
    AVSCode: str
    CVV2Reply: str
    acquirerId: str
    bin: str
    cardBrand: str
    cardType: str
    ccCardNumber: str
    ccExpMonth: str
    ccExpYear: str
    challengePreferenceReason: str
    clientUniqueId: str
    isPrepaid: str
    issuerBankName: str
    issuerCountry: str
    issuerDeclineCode: str
    issuerDeclineReason: str
    last4Digits: str
    orderId: str
    transactionType: str


class RegisterGooglePayDomainsResponse(TypedDict, total=False):
    """``/registerGooglePayDomains``"""

    internalRequestId: int
    status: str
    errCode: int
    reason: str
    version: str
    domains: list[DomainResult]
    merchantId: str
    merchantSiteId: str
    clientRequestId: str
    merchantName: str


class SettleTransactionResponse(TypedDict, total=False):
    """``/settleTransaction``"""

    merchantId: str
    merchantSiteId: str
    internalRequestId: int
    transactionId: str
    externalTransactionId: str
    status: str
    transactionStatus: str
    authCode: str
    errCode: int
    reason: str
    paymentMethodErrorCode: int
    paymentMethodErrorReason: str
    gwErrorCode: int
    gwErrorReason: str
    gwExtendedErrorCode: int
    customData: str
    version: str
    clientRequestId: str
    isAFT: str
    AVSCode: str
    CVV2Reply: str
    acquirerId: str
    bin: str
    cardBrand: str
    cardType: str
    ccCardNumber: str
    ccExpMonth: str
    ccExpYear: str
    challengePreferenceReason: str
    clientUniqueId: str
    isPrepaid: str
    issuerBankName: str
    issuerCountry: str
    issuerDeclineCode: str
    issuerDeclineReason: str
    last4Digits: str
    orderId: str
    transactionType: str
    merchantAdviceCode: str
    processedBrand: str


class SuspendUPOResponse(TypedDict, total=False):
    """``/suspendUPO``"""

    merchantId: str
    merchantSiteId: str
    internalRequestId: int
    clientRequestId: str
    status: str
    errCode: int
    reason: str
    version: str


class UnregisterGooglePayDomainsResponse(TypedDict, total=False):
    """``/unregisterGooglePayDomains``"""

    internalRequestId: int
    status: str
    errCode: int
    reason: str
    version: str
    domains: list[DomainResult]
    merchantName: str
    merchantId: str
    merchantSiteId: str
    clientRequestId: str


class UpdateOrderResponse(TypedDict, total=False):
    """``/updateOrder``"""

    sessionToken: str
    orderId: str
    merchantId: str
    merchantSiteId: str
    userTokenId: str
    clientUniqueId: str
    clientRequestId: str
    internalRequestId: int
    merchantDetails: MerchantDetailsResult
    status: str
    errCode: int
    reason: str
    version: str


class UpdateUserResponse(TypedDict, total=False):
    """``/updateUser``"""

    merchantId: str
    merchantSiteId: str
    internalRequestId: int
    clientRequestId: str
    status: str
    errCode: int
    reason: str
    version: str
    userId: int | str


class Verify3dResponse(TypedDict, total=False):
    """``/verify3d``"""

    sessionToken: str
    merchantId: str
    merchantSiteId: str
    userTokenId: str
    clientUniqueId: str
    internalRequestId: int
    status: str
    transactionStatus: str
    paymentOption: PaymentOptionResult
    merchantDetails: MerchantDetailsResult
    errCode: int
    reason: str
    gwErrorCode: int
    gwErrorReason: str
    gwExtendedErrorCode: int
    version: str
    externalTransactionId: str
    transactionId: str
    authCode: str
    transactionType: str
    customData: str
    fraudDetails: FraudDetailsResult
    orderId: str
    clientRequestId: str


class VoidTransactionResponse(TypedDict, total=False):
    """``/voidTransaction``"""

    merchantId: str
    merchantSiteId: str
    internalRequestId: int
    transactionId: str
    externalTransactionId: str
    status: str
    transactionStatus: str
    authCode: str
    errCode: int
    reason: str
    paymentMethodErrorCode: int
    paymentMethodErrorReason: str
    gwErrorCode: int
    gwErrorReason: str
    gwExtendedErrorCode: int
    customData: str
    version: str
    clientRequestId: str
    errReason: str
    AVSCode: str
    CVV2Reply: str
    acquirerId: str
    bin: str
    cardBrand: str
    cardType: str
    ccCardNumber: str
    ccExpMonth: str
    ccExpYear: str
    challengePreferenceReason: str
    clientUniqueId: str
    isPrepaid: str
    issuerBankName: str
    issuerCountry: str
    issuerDeclineCode: str
    issuerDeclineReason: str
    last4Digits: str
    orderId: str
    transactionType: str
    merchantAdviceCode: str
    processedBrand: str


class WithdrawalApproveRequestResponse(TypedDict, total=False):
    """``/withdrawal/approveRequest``"""

    merchantId: int | str
    merchantSiteId: int | str
    version: str
    status: str
    errCode: int
    reason: str
    wdRequestStatus: str
    wdOrderStatus: str
    wdRequestId: int
    wdOrderId: int
    merchantWDRequestId: str
    userAccountId: str
    pmRedirectUrl: str
    wdOrderStaus: str


class WithdrawalCancelRequestResponse(TypedDict, total=False):
    """``/withdrawal/cancelRequest``"""

    merchantId: int | str
    merchantSiteId: int | str
    version: str
    status: str
    errCode: int
    reason: str
    wdRequestStatus: str
    wdRequestId: int
    merchantWDRequestId: str
    userAccountId: str


class WithdrawalDeclineRequestResponse(TypedDict, total=False):
    """``/withdrawal/declineRequest``"""

    merchantId: int | str
    merchantSiteId: int | str
    version: str
    status: str
    errCode: int
    reason: str
    wdRequestStatus: str
    wdRequestId: int
    merchantWDRequestId: int | str
    userAccountId: str


class WithdrawalDeleteWithdrawalOrderResponse(TypedDict, total=False):
    """``/withdrawal/deleteWithdrawalOrder``"""

    merchantId: int | str
    merchantSiteId: int | str
    version: str
    status: str
    errCode: int
    reason: str
    wdOrderId: int
    merchantWDOrderId: str
    userAccountId: str


class WithdrawalGetCandidatesForRefundResponse(TypedDict, total=False):
    """``/withdrawal/getCandidatesForRefund``"""

    merchantId: int | str
    merchantSiteId: int | str
    version: str
    status: str
    errCode: int
    reason: str
    transactionDetailList: RefundCandidateResult | list[RefundCandidateResult]
    transactionsDetailList: RefundCandidateResult | list[RefundCandidateResult]


class WithdrawalGetNetDepositsResponse(TypedDict, total=False):
    """``/withdrawal/getNetDeposits``"""

    merchantId: int | str
    merchantSiteId: int | str
    netDeposits: NetDepositsResult
    version: str
    status: str
    errCode: int
    reason: str


class WithdrawalGetOrderIdsResponse(TypedDict, total=False):
    """``/withdrawal/getOrderIds``"""

    merchantId: int | str
    merchantSiteId: int | str
    version: str
    status: str
    errCode: int
    reason: str
    wdOrderIds: str
    totalCount: str
    wdOrdersId: str


class WithdrawalGetOrdersResponse(TypedDict, total=False):
    """``/withdrawal/getOrders``"""

    merchantId: int | str
    merchantSiteId: int | str
    merchantSiteName: str
    version: str
    status: str
    errCode: int
    reason: str
    orders: OrdersResult
    totalCount: str


class WithdrawalGetRequestsResponse(TypedDict, total=False):
    """``/withdrawal/getRequests``"""

    merchantId: int | str
    merchantSiteId: int | str
    merchantSiteName: str
    version: str
    status: str
    errCode: int
    reason: str
    withdrawalRequest: WithdrawalRequestResult
    totalCount: str


class WithdrawalGetUserPaymentMethodNetDepositsResponse(TypedDict, total=False):
    """``/withdrawal/getUserPaymentMethodNetDeposits``"""

    merchantId: int | str
    merchantSiteId: int | str
    userPaymentMethods: UserPaymentMethodsResult
    version: str
    status: str
    errCode: int
    reason: str


class WithdrawalPlaceWithdrawalOrderResponse(TypedDict, total=False):
    """``/withdrawal/placeWithdrawalOrder``"""

    merchantId: int | str
    merchantSiteId: int | str
    version: str
    status: str
    errCode: int
    reason: str
    wdRequestStatus: str
    wdOrderStatus: str
    wdRequestId: int
    wdOrderId: int
    merchantWDRequestId: str
    merchantWDOrderId: str
    userAccountId: str
    pmRedirectUrl: str


class WithdrawalSealRequestResponse(TypedDict, total=False):
    """``/withdrawal/sealRequest``"""

    merchantId: int | str
    merchantSiteId: int | str
    version: str
    status: str
    errCode: int
    reason: str
    wdRequestStatus: str
    wdRequestId: int
    merchantWDRequestId: str
    userAccountId: str


class WithdrawalSettleOrdersInBatchResponse(TypedDict, total=False):
    """``/withdrawal/settleOrdersInBatch``"""

    merchantId: int | str
    merchantSiteId: int | str
    version: str
    status: str
    errCode: int
    reason: str
    orders: str | list[UpdatedOrderResult]


class WithdrawalSettleWithdrawalOrderResponse(TypedDict, total=False):
    """``/withdrawal/settleWithdrawalOrder``"""

    merchantId: int | str
    merchantSiteId: int | str
    version: str
    status: str
    errCode: int
    reason: str
    wdRequestStatus: str
    wdOrderStatus: str
    wdRequestId: int
    wdOrderId: int
    merchantWDRequestId: str
    merchantWDOrderId: str
    userAccountId: str


class WithdrawalSubmitRequestResponse(TypedDict, total=False):
    """``/withdrawal/submitRequest``"""

    merchantId: int | str
    merchantSiteId: int | str
    version: str
    status: str
    errCode: int
    reason: str
    wdRequestStatus: str
    wdRequestId: int
    merchantWDRequestId: str
    userId: str
    userAccountId: str
    pmRedirectUrl: str


class WithdrawalUpdateNetDepositValueResponse(TypedDict, total=False):
    """``/withdrawal/updateNetDepositValue``"""

    merchantId: int | str
    merchantSiteId: int | str
    version: str
    status: str
    errCode: int
    reason: str


class WithdrawalUpdateOrdersDetailsResponse(TypedDict, total=False):
    """``/withdrawal/updateOrdersDetails``"""

    merchantId: int | str
    merchantSiteId: int | str
    version: str
    status: str
    errCode: int
    reason: str
    orders: list[UpdatedOrderResult]
