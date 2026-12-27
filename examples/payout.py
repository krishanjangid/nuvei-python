"""Send money to a card the customer has paid with before."""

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

sale = client.payments.payment(
    sessionToken=client.get_session_token()["sessionToken"],
    clientUniqueId=f"example-{uuid.uuid4().hex}",
    transactionType="Sale",
    amount="20.00",
    currency="USD",
    paymentOption={"card": CARD},
    userTokenId=customer,
    billingAddress={"country": "US", "email": "jane.smith@example.com"},
    deviceDetails={"ipAddress": "203.0.113.10"},
)
if not is_approved(sale):
    raise SystemExit(f"Not approved: {sale['transactionStatus']} {sale.get('gwErrorReason')}")

payout = client.financial.payout(
    clientUniqueId=f"example-{uuid.uuid4().hex}",
    userTokenId=customer,
    userPaymentOption={"userPaymentOptionId": sale["paymentOption"]["userPaymentOptionId"]},
    amount="5.00",
    currency="USD",
    comment="Example payout",
    deviceDetails={"ipAddress": "203.0.113.10"},
)
print("Payout:", payout["transactionStatus"], payout["transactionId"])
