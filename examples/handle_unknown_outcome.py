"""Find out what happened to a payment whose answer never arrived.

The first client gives up after a tenth of a second, so Nuvei gets the payment but the answer is lost.
"""

from __future__ import annotations

import os
import time
import uuid

import httpx

from nuvei import APIError, ConnectError, Nuvei, UnknownOutcomeError, is_approved

# One of Nuvei's published test cards. Never put a real card number in code.
CARD = {
    "cardNumber": "4761344136141390",
    "cardHolderName": "Jane Smith",
    "expirationMonth": "12",
    "expirationYear": "2030",
    "CVV": "217",
}


def create_client(timeout: httpx.Timeout | None = None) -> Nuvei:
    return Nuvei(
        merchant_id=os.environ["NUVEI_MERCHANT_ID"],
        merchant_site_id=os.environ["NUVEI_MERCHANT_SITE_ID"],
        merchant_secret_key=os.environ["NUVEI_SECRET_KEY"],
        environment="test",
        timeout=timeout,
    )


client = create_client()
impatient_client = create_client(httpx.Timeout(30, read=0.1))

# Save this ID before you send the payment. It is the only way to find the payment afterwards.
client_unique_id = f"example-{uuid.uuid4().hex}"
session = client.get_session_token()

try:
    payment = impatient_client.payments.payment(
        sessionToken=session["sessionToken"],
        clientUniqueId=client_unique_id,
        transactionType="Sale",
        amount="10.00",
        currency="USD",
        paymentOption={"card": CARD},
        billingAddress={"country": "US", "email": "jane.smith@example.com"},
        deviceDetails={"ipAddress": "203.0.113.10"},
    )
except ConnectError:
    raise SystemExit("Not sent. It is safe to try again.") from None
except UnknownOutcomeError as error:
    print("Outcome unknown:", type(error).__name__)
else:
    raise SystemExit(f"The answer arrived in time: {payment['transactionStatus']}")

# Look the payment up. Do not send it again: the customer could pay twice.
for _ in range(10):
    time.sleep(3)
    try:
        details = client.payments.get_transaction_details(clientUniqueId=client_unique_id)
    except APIError as error:
        if error.err_code != 9146:  # 9146: no such transaction, or not searchable yet
            raise
        print("Not found yet")
        continue
    print("Approved" if is_approved(details) else "Not approved", details["transactionDetails"]["transactionId"])
    break
else:
    print("Still not found. Keep the order open and check again later.")
