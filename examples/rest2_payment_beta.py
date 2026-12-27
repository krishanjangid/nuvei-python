"""Charge a card with Nuvei's REST 2.0 API (Beta).

This script follows the SDK's README and has not been run against Nuvei. For live payments use REST 1.0: see
sale.py. REST 1.0 keys do not work here.
"""

import os
import uuid
from decimal import Decimal

from nuvei.v2 import NuveiV2, get_status, is_approved

client = NuveiV2(api_key=os.environ["NUVEI_V2_API_KEY"], environment="test")

payment = client.payments.create(
    {
        "processingEntityId": os.environ["NUVEI_V2_ENTITY_ID"],
        "amount": Decimal("10.00"),
        "currency": "USD",
        "transactionType": "Sale",
        "paymentOption": {
            "store": "none",
            "card": {  # one of Nuvei's published test cards
                "cardNumber": "4761344136141390",
                "cardHolderName": "Jane Smith",
                "expirationMonth": "12",
                "expirationYear": "30",
                "cvv": "217",
            },
        },
    },
    idempotency_key=f"example-{uuid.uuid4().hex}",
)
if is_approved(payment):
    print("Approved:", payment["paymentId"])
else:
    print("Not approved:", get_status(payment))
