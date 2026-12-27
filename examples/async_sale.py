"""Charge a card with the async client."""

import asyncio
import os
import uuid

from nuvei import AsyncNuvei, is_approved

# One of Nuvei's published test cards. Never put a real card number in code.
CARD = {
    "cardNumber": "4761344136141390",
    "cardHolderName": "Jane Smith",
    "expirationMonth": "12",
    "expirationYear": "2030",
    "CVV": "217",
}


async def main() -> None:
    async with AsyncNuvei(
        merchant_id=os.environ["NUVEI_MERCHANT_ID"],
        merchant_site_id=os.environ["NUVEI_MERCHANT_SITE_ID"],
        merchant_secret_key=os.environ["NUVEI_SECRET_KEY"],
        environment="test",
    ) as client:
        session = await client.get_session_token()
        payment = await client.payments.payment(
            sessionToken=session["sessionToken"],
            clientUniqueId=f"example-{uuid.uuid4().hex}",
            transactionType="Sale",
            amount="10.00",
            currency="USD",
            paymentOption={"card": CARD},
            billingAddress={"country": "US", "email": "jane.smith@example.com"},
            deviceDetails={"ipAddress": "203.0.113.10"},
        )

    if is_approved(payment):
        print("Approved:", payment["transactionId"])
    else:
        print("Not approved:", payment["transactionStatus"], payment.get("gwErrorReason"))


asyncio.run(main())
