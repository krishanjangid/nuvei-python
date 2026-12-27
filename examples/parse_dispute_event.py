"""Read a chargeback event. Verify it first: see verify_event_webhook.py. This script needs no keys."""

import json

from nuvei.disputes import AlertEvent, ChargebackEvent, parse_dispute_event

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

event = parse_dispute_event(raw_body)
if isinstance(event, ChargebackEvent):
    print("Order:", event.client_unique_id, "Transaction:", event.transaction_id)
    print("Amount:", event.amount, event.currency)
    print("Answer before:", event.due_date)
    if event.reason_code:
        print("Reason:", event.reason_code.category.value, "-", event.reason_code.description)
elif isinstance(event, AlertEvent):
    print("Alert before a chargeback:", event.ethoca_id)
elif event is None:
    print("Not a dispute event")
