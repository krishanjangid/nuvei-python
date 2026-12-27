"""Charge a card in one step."""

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

payment = client.payments.payment(
    sessionToken=client.get_session_token()["sessionToken"],
    clientUniqueId=f"example-{uuid.uuid4().hex}",
    transactionType="Sale",
    amount="10.00",
    currency="USD",
    paymentOption={"card": CARD},
    billingAddress={"country": "US", "email": "jane.smith@example.com"},
    deviceDetails={"ipAddress": "203.0.113.10"},
)

# "status" only says that Nuvei handled the request. is_approved checks the transaction itself.
if is_approved(payment):
    print("Approved:", payment["transactionId"])
else:
    print("Not approved:", payment["transactionStatus"], payment.get("gwErrorReason"))
