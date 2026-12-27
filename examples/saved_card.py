"""Save a card with the first payment, then charge it again without the customer."""

import os
import uuid

from nuvei import Nuvei, is_approved

# One of Nuvei's published test cards. Never put a real card number in code.
CARD = {
    "cardNumber": "4761344136141390",
    "cardHolderName": "Jane Smith",
    "expirationMonth": "12",
    "expirationYear": "2030",
    "CVV": "217",
}

client = Nuvei(
    merchant_id=os.environ["NUVEI_MERCHANT_ID"],
    merchant_site_id=os.environ["NUVEI_MERCHANT_SITE_ID"],
    merchant_secret_key=os.environ["NUVEI_SECRET_KEY"],
    environment="test",
)

customer = f"customer-{uuid.uuid4().hex}"

# userTokenId makes Nuvei save the card. isRebilling "0" marks the first payment of a series.
first = client.payments.payment(
    sessionToken=client.get_session_token()["sessionToken"],
    clientUniqueId=f"example-{uuid.uuid4().hex}",
    transactionType="Sale",
    amount="10.00",
    currency="USD",
    paymentOption={"card": CARD},
    userTokenId=customer,
    isRebilling="0",
    billingAddress={"country": "US", "email": "jane.smith@example.com"},
    deviceDetails={"ipAddress": "203.0.113.10"},
)
if not is_approved(first):
    raise SystemExit(f"Not approved: {first['transactionStatus']} {first.get('gwErrorReason')}")
saved_card = first["paymentOption"]["userPaymentOptionId"]
print("First payment:", first["transactionId"])

# You need the customer's consent for this one.
later = client.payments.payment(
    sessionToken=client.get_session_token()["sessionToken"],
    clientUniqueId=f"example-{uuid.uuid4().hex}",
    transactionType="Sale",
    amount="5.00",
    currency="USD",
    userTokenId=customer,
    isRebilling="1",
    rebillingType="MIT",
    relatedTransactionId=first["transactionId"],
    paymentOption={"userPaymentOptionId": saved_card},
    billingAddress={"country": "US", "email": "jane.smith@example.com"},
    deviceDetails={"ipAddress": "203.0.113.10"},
)
print("Later payment:", later["transactionStatus"], later["transactionId"])
