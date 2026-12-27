"""Check that a Control Panel event, such as a chargeback, comes from Nuvei.

The script signs an event itself, so it runs without a real one. In your app, ``raw_body`` is the request
body and ``checksum`` is the request header of that name.
"""

import hashlib
import json
import os

from nuvei import verify_event_webhook

secret_key = os.environ["NUVEI_SECRET_KEY"]

raw_body = json.dumps(
    {
        "ClientId": 12125,
        "EventType": "Chargeback",
        "EventDateUTC": "2026-02-04T09:32:07.445Z",
        "EventCorrelationId": "vrol:1001",
        "Chargeback": {
            "Date": "2026-01-03T20:33:18.021Z",
            "ChargebackStatusCategory": "Regular",
            "Type": "Chargeback",
            "Amount": 45.24,
            "Currency": "EUR",
            "ChargebackReason": "10.4 - Other Fraud-Card Absent Environment",
            "DisputeDueDate": "2026-03-04T09:32:07.445Z",
            "DisputeId": "dispute-1001",
        },
        "TransactionDetails": {"TransactionId": 2110000000017245577, "ClientUniqueId": "order-1001"},
    }
).encode()
checksum = hashlib.sha256(secret_key.encode() + raw_body).hexdigest()

print("Genuine:", verify_event_webhook(raw_body, checksum, secret_key))
print("Amount changed:", verify_event_webhook(raw_body.replace(b"45.24", b"4.24"), checksum, secret_key))
print("No checksum header:", verify_event_webhook(raw_body, None, secret_key))
