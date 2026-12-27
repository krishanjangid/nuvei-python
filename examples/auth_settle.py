"""Hold an amount on a card, then take part of it."""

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

auth = client.payments.payment(
    sessionToken=client.get_session_token()["sessionToken"],
    clientUniqueId=f"example-{uuid.uuid4().hex}",
    transactionType="Auth",
    amount="100.00",
    currency="USD",
    paymentOption={"card": CARD},
    billingAddress={"country": "US", "email": "jane.smith@example.com"},
    deviceDetails={"ipAddress": "203.0.113.10"},
)
if not is_approved(auth):
    raise SystemExit(f"Not authorized: {auth['transactionStatus']} {auth.get('gwErrorReason')}")
print("Authorized:", auth["transactionId"])

settle = client.financial.settle_transaction(
    clientUniqueId=f"example-{uuid.uuid4().hex}",
    relatedTransactionId=auth["transactionId"],
    authCode=auth["authCode"],
    amount="60.00",
    currency="USD",
)
print("Settle:", settle["transactionStatus"], settle["transactionId"])
