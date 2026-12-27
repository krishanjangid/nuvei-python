"""Charge a card, then give the money back in two parts."""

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

sale = client.payments.payment(
    sessionToken=client.get_session_token()["sessionToken"],
    clientUniqueId=f"example-{uuid.uuid4().hex}",
    transactionType="Sale",
    amount="10.00",
    currency="USD",
    paymentOption={"card": CARD},
    billingAddress={"country": "US", "email": "jane.smith@example.com"},
    deviceDetails={"ipAddress": "203.0.113.10"},
)
if not is_approved(sale):
    raise SystemExit(f"Not approved: {sale['transactionStatus']} {sale.get('gwErrorReason')}")
print("Sale:", sale["transactionId"])

for amount in ("4.00", "6.00"):
    refund = client.financial.refund_transaction(
        clientUniqueId=f"example-{uuid.uuid4().hex}",
        relatedTransactionId=sale["transactionId"],
        authCode=sale["authCode"],
        amount=amount,
        currency="USD",
    )
    print(f"Refund of {amount}:", refund["transactionStatus"], refund["transactionId"])
