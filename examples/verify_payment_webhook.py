"""Check that a payment webhook (DMN) comes from Nuvei.

The script signs a webhook itself, so it runs without a real one. In your app, ``raw_body`` is the request body.
"""

import os
from urllib.parse import parse_qs, urlencode

from nuvei import calculate_checksum, verify_webhook

secret_key = os.environ["NUVEI_SECRET_KEY"]

webhook = {  # the signed fields, in the order Nuvei signs them
    "totalAmount": "10.00",
    "currency": "USD",
    "responseTimeStamp": "2026-12-27.12:00:00",
    "PPP_TransactionID": "1001",
    "Status": "APPROVED",
    "productId": "NA",
}
webhook["advanceResponseChecksum"] = calculate_checksum([secret_key, *webhook.values()])
webhook["clientUniqueId"] = "order-1001"
raw_body = urlencode(webhook)


def check(body: str) -> bool:
    params = parse_qs(body, keep_blank_values=True)
    return verify_webhook(params, secret_key, raise_on_failure=False)


print("Genuine:", check(raw_body))
print("Amount changed:", check(raw_body.replace("10.00", "1000.00")))

# The signature does not cover clientUniqueId, so also compare the amount and currency with your order.
print("Order changed:", check(raw_body.replace("order-1001", "order-2002")))
