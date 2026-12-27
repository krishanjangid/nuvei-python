"""Dispute events and reason codes, with the examples from Nuvei's guides.

https://docs.nuvei.com/documentation/integration/webhooks/control-panel
"""

from __future__ import annotations

import hashlib
import json
from decimal import Decimal
from typing import Any

import httpx
import pytest

from nuvei import ValidationError, verify_event_webhook
from nuvei.disputes import (
    ALERT_DECISIONS,
    DISPUTE_STATUSES,
    REASON_CODES,
    AlertEvent,
    ChargebackEvent,
    DisputeActionResult,
    DisputeFileResult,
    RdrEvent,
    ReasonCategory,
    StatusCategory,
    find_reason_code,
    parse_dispute_event,
)
from nuvei.v2 import NuveiV2
from tests.test_webhook import TestVerifyEventWebhook as PublishedExample

SECRET = "k-secret"
DISPUTE_ID = "FRI3dJoEHQ/f8gaGUi86So4F8AQiznNgxWZFLvDJVxhBU3tq0kzakLH6wWpM+Llc"

CHARGEBACK: dict[str, Any] = {
    "ClientId": 12125,
    "ClientName": "newClient23",
    "EventType": "Chargeback",
    "EventDateUTC": "2026-02-04T09:32:07.445Z",
    "EventCorrelationId": "vrol:5518150360:2602040932069389",
    "Chargeback": {
        "Date": "2026-01-03T20:33:18.021Z",
        "ChargebackStatusCategory": None,
        "Type": "Chargeback",
        "Status": "First Chargeback is closed in card holder favour",
        "Amount": 45.24,
        "Currency": "EUR",
        "ReportedAmount": "45.24",
        "ReportedCurrency": "EUR",
        "ISOCurrency": "EUR",
        "ChargebackReason": "10.4 - Other Fraud-Card Absent Environment",
        "ReasonMessage": "Other Fraud-Card Absent Environment",
        "DisputeDueDate": "2026-03-04T09:32:07.445Z",
        "ChargebackReasonCategory": "Fraud",
        "DisputeId": "Mjg0MDI0MnwyMDI2LTAxLTAzIDIwOjMzOjE4LjAyMTM1OTc=",
        "DisputeEventId": "NTEwNjQ0N3wyMDI2LTAyLTA0IDA5OjMyOjA3LjA1MjQ1Nzk=",
        "DisputeUnifiedStatusCode": "FC-CLSD-CHF",
    },
    "TransactionDetails": {
        "TransactionId": 2110000000017245577,
        "ClientUniqueId": "V123456789b5a",
        "MaskedCardNumber": "123456******1234",
        "Arn": "05295314304000000000142",
    },
}
ALERT: dict[str, Any] = {
    "ClientId": 15830,
    "EventType": "Pre-Chargeback Alert",
    "EventCorrelationId": "generated guid",
    "Alert": {
        "AlertReceivedDate": "2018-02-27T04:33:04.000",
        "EthocaId": "kEYWGEwlBpWqfthbLEbKIXYTC",
        "AlertType": "issuer_alert",
        "MaskedCreditCard": "1***********4444",
        "ARN": "64738272371643523456435",
        "Amount": 10,
        "Currency": "USD",
        "TransactionId": "abcd1234567890",
        "Refunded": False,
        "Decision": None,
        "RefundTransactionID": 0,
    },
    "TransactionDetails": {
        "TransactionId": 2110000000002089574,
        "Email": "jane@example.com",
        "ClientUniqueId": "61038",
        "AuthCode": "12345678",
    },
}
EXTERNAL_ALERT: dict[str, Any] = {
    "ClientId": 12125,
    "EventType": "Ethoca External Alert",
    "EventCorrelationId": "84198069-b2ee-4057-baab-f0dccc4e5b4c",
    "Alert": {
        "AlertReceivedDate": "2018-02-27T04:33:04Z",
        "EthocaId": "kEYWGEwlBpWqfthbLEbKIXYTC",
        "AlertType": "issuer_alert",
        "MaskedCreditCard": "123456******1234",
        "Arn": "64738272371643523456435",
        "ChargebackAmount": 340.6,
        "ChargebackCurrency": "USD",
    },
    "TransactionDetails": {"TransactionId": "1234567890", "AuthCode": "A123456", "ChargebackReasonCode": "A890"},
}
RDR: dict[str, Any] = {
    "EventType": "RDR External Alert",
    "ClientId": 12125,
    "RDREvent": {
        "ReportedAmount": 48.86,
        "ReportedCurrency": "USD",
        "ChargebackReasonCode": "10.4",
        "Status": "Accepted",
        "CaseId": 968200422,
    },
    "TransactionDetails": {"ARN": "74424653068213152629736", "AuthCode": "25478"},
}
IMAGE_CALLBACK: dict[str, Any] = {
    "ClientId": 12125,
    "EventType": "Dispute API Image Callback",
    "EventCorrelationId": "7020f790-9ced-473b-82c5-0b0f4d95e089",
    "Callback": {
        "CorrelationId": "7020f790-9ced-473b-82c5-0b0f4d95e089",
        "ImageId": "MjI0MDV+MjAyNC0xMi0yNiAxMjoxNjo1Ni44MDAzODUx",
        "Result": "SUCCESS",
    },
}
ACTION_CALLBACK: dict[str, Any] = {
    "EventType": "Dispute API Callback",
    "ClientId": 12125,
    "DisputeId": DISPUTE_ID,
    "Result": "Success",
}
EVENTS = [CHARGEBACK, ALERT, EXTERNAL_ALERT, RDR, IMAGE_CALLBACK, ACTION_CALLBACK]


def body(event: dict[str, Any], section: str | None = None, **changes: Any) -> bytes:
    if section:
        changes = {section: {**event[section], **changes}}
    return json.dumps({**event, **changes}).encode()


def chargeback(**changes: Any) -> ChargebackEvent:
    event = parse_dispute_event(body(CHARGEBACK, "Chargeback", **changes))
    assert isinstance(event, ChargebackEvent)
    return event


class TestChargeback:
    def test_example(self):
        event = chargeback()
        assert event.event_type == "Chargeback"
        assert event.client_id == "12125"
        assert event.event_date == "2026-02-04T09:32:07.445Z"
        assert not event.is_retrieval
        assert event.status_category is None
        assert event.status_code == "FC-CLSD-CHF"
        assert event.status == DISPUTE_STATUSES[event.status_code]
        assert (event.amount, event.currency) == (Decimal("45.24"), "EUR")
        assert (event.reported_amount, event.reported_currency) == (Decimal("45.24"), "EUR")
        assert event.reason_code == REASON_CODES["10.4"]
        assert event.due_date == "2026-03-04T09:32:07.445Z"
        assert event.dispute_id == CHARGEBACK["Chargeback"]["DisputeId"]
        assert event.transaction_id == "2110000000017245577"
        assert event.client_unique_id == "V123456789b5a"
        assert event.arn == "05295314304000000000142"
        assert event.raw["Chargeback"]["ISOCurrency"] == "EUR"

    def test_signed_example_with_the_older_field_name(self):
        """The example with a checksum has StatusCategory, not ChargebackStatusCategory."""
        event = parse_dispute_event(PublishedExample.BODY)
        assert isinstance(event, ChargebackEvent)
        assert event.status_category is StatusCategory.REGULAR
        assert event.amount == Decimal("10.25")
        assert event.chargeback_date == "09/04/2018 10:37:17"
        assert event.due_date is None

    def test_retrieval_request(self):
        assert chargeback(Type="Retrieval").is_retrieval

    @pytest.mark.parametrize(
        ("text", "expected"),
        [
            ("Regular", StatusCategory.REGULAR),
            ("cancelled", StatusCategory.CANCELLED),
            ("Canceled", StatusCategory.CANCELLED),
            ("Duplicate", StatusCategory.DUPLICATE),
            ("RDR-Refund", StatusCategory.RDR_REFUND),
            ("Soft_CB", StatusCategory.SOFT_CHARGEBACK),
            ("Something new", None),
            ("", None),
        ],
    )
    def test_status_category(self, text, expected):
        event = chargeback(ChargebackStatusCategory=text)
        assert event.status_category is expected
        assert event.raw["Chargeback"]["ChargebackStatusCategory"] == text

    def test_unknown_reason_is_kept_as_text(self):
        event = chargeback(ChargebackReason="99.9 - New reason")
        assert event.reason == "99.9 - New reason"
        assert event.reason_code is None


class TestOtherEvents:
    def test_alert_for_a_nuvei_payment(self):
        event = parse_dispute_event(body(ALERT))
        assert isinstance(event, AlertEvent)
        assert not event.is_external
        assert event.alert_type in ALERT_DECISIONS
        assert (event.amount, event.currency) == (Decimal("10"), "USD")
        assert event.refunded is False
        assert event.refund_transaction_id is None
        assert event.transaction_id == "2110000000002089574"
        assert event.scheme_transaction_id == "abcd1234567890"
        assert event.arn == "64738272371643523456435"

    def test_refunded_alert(self):
        event = parse_dispute_event(body(ALERT, "Alert", Refunded="True", RefundTransactionID=113000000235656))
        assert isinstance(event, AlertEvent)
        assert event.refunded is True
        assert event.refund_transaction_id == "113000000235656"

    def test_alert_for_a_payment_made_elsewhere(self):
        event = parse_dispute_event(body(EXTERNAL_ALERT))
        assert isinstance(event, AlertEvent)
        assert event.is_external
        assert (event.amount, event.currency) == (Decimal("340.6"), "USD")
        assert event.transaction_id is None
        assert event.scheme_transaction_id == "1234567890"
        assert event.refunded is None
        assert event.correlation_id == "84198069-b2ee-4057-baab-f0dccc4e5b4c"
        assert event.alert_received_date == "2018-02-27T04:33:04Z"

    def test_rdr_case(self):
        event = parse_dispute_event(body(RDR))
        assert isinstance(event, RdrEvent)
        assert (event.status, event.case_id) == ("Accepted", "968200422")
        assert event.amount == Decimal("48.86")
        assert event.reason_code == REASON_CODES["10.4"]

    def test_event_about_something_else(self):
        assert parse_dispute_event(b'{"EventType": "Instant Settlement"}') is None

    @pytest.mark.parametrize("event", EVENTS, ids=lambda event: event["EventType"])
    def test_repr_hides_the_raw_event(self, event):
        text = repr(parse_dispute_event(body(event)))
        assert "raw" not in text
        assert "***" not in text
        assert "@" not in text


class TestMalformedEvents:
    @pytest.mark.parametrize(
        "raw",
        [
            None,
            5,
            b"",
            b"[]",
            b"null",
            b"\xff",
            "not json",
            b"{}",
            b'{"EventType": null}',
            b'{"EventType": ["Chargeback"]}',
            b'{"EventType": "Chargeback"}',
            b'{"EventType": "Chargeback", "Chargeback": []}',
            b'{"EventType": "Chargeback", "Chargeback": {}, "TransactionDetails": "x"}',
            b'{"EventType": "Chargeback", "Chargeback": {"Amount": NaN}}',
            b'{"EventType": "Chargeback", "Chargeback": {"Amount": "NaN"}}',
            b'{"EventType": "Chargeback", "Chargeback": {"Amount": true}}',
            b'{"EventType": "Chargeback", "Chargeback": {"Status": {}}}',
            b'{"EventType": "Pre-Chargeback Alert"}',
            b'{"EventType": "RDR External Alert"}',
            b'{"EventType": "Dispute API Image Callback"}',
            b"[" * 200_000,
        ],
        ids=lambda raw: repr(raw)[:60],
    )
    def test_is_a_validation_error(self, raw):
        with pytest.raises(ValidationError):
            parse_dispute_event(raw)

    def test_message_has_no_values_from_the_event(self):
        with pytest.raises(ValidationError) as caught:
            chargeback(Amount="4111111111111111x")
        assert "4111" not in str(caught.value)
        assert caught.value.__cause__ is None


class TestReasonCodes:
    @pytest.mark.parametrize(
        ("reason", "scheme", "category"),
        [
            ("10.4", "Visa", ReasonCategory.FRAUD),
            ("11.2 - Declined Authorization", "Visa", ReasonCategory.AUTHORIZATION),
            ("4837", "Mastercard", ReasonCategory.FRAUD),
            ("4853", "Mastercard", ReasonCategory.CONSUMER),
            ("4521", "Amex", ReasonCategory.AUTHORIZATION),
            ("4516", "Amex", ReasonCategory.RETRIEVAL_UNANSWERED),
            ("6014", "Amex", ReasonCategory.RETRIEVAL),
            ("b24", "Diners/Discover", ReasonCategory.PROCESSING),
        ],
    )
    def test_lookup(self, reason, scheme, category):
        found = find_reason_code(reason)
        assert found is not None
        assert (found.scheme, found.category) == (scheme, category)

    @pytest.mark.parametrize("reason", [None, "", "  ", "0000", "Other Fraud", 10.4])
    def test_unknown(self, reason):
        assert find_reason_code(reason) is None

    def test_no_code_belongs_to_two_schemes(self):
        from nuvei._dispute_codes import REASON_CODE_ROWS

        assert len(REASON_CODES) == len(REASON_CODE_ROWS) == 95

    def test_table_cannot_be_changed(self):
        with pytest.raises(TypeError):
            REASON_CODES["10.4"] = None  # type: ignore[index]


def deliver(event: dict[str, Any]) -> Any:
    """Sign *event* as Nuvei does, then verify and parse it as a merchant would."""
    raw = body(event)
    checksum = hashlib.sha256(SECRET.encode() + raw).hexdigest()
    assert verify_event_webhook(raw, checksum, SECRET)
    return parse_dispute_event(raw)


def test_a_dispute_from_event_to_outcome():
    requests: list[httpx.Request] = []

    def nuvei(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        if request.url.path.endswith("/files"):
            uploaded = {"correlationId": IMAGE_CALLBACK["Callback"]["CorrelationId"], "name": "proof.pdf"}
            return httpx.Response(200, json={"file": uploaded, "result": {"status": "SUCCESS"}})
        return httpx.Response(200, json={"disputeEventId": "55333abc422"})

    opened = deliver(
        {
            **CHARGEBACK,
            "Chargeback": {
                **CHARGEBACK["Chargeback"],
                "DisputeId": DISPUTE_ID,
                "ChargebackStatusCategory": "Regular",
                "DisputeUnifiedStatusCode": "FC",
            },
        }
    )
    assert isinstance(opened, ChargebackEvent)
    assert opened.status_category is StatusCategory.REGULAR
    assert opened.reason_code is not None and opened.reason_code.category is ReasonCategory.FRAUD
    assert opened.dispute_id is not None and opened.amount is not None and opened.currency is not None

    with httpx.Client(transport=httpx.MockTransport(nuvei)) as http:
        client = NuveiV2(api_key="key", environment="test", http_client=http)
        upload = client.disputes.upload_file("entity", {"file": {"name": "proof.pdf", "data": "JVBERi0="}})

        file = deliver(IMAGE_CALLBACK)
        assert isinstance(file, DisputeFileResult)
        assert file.upload_correlation_id == upload["file"]["correlationId"]
        assert file.image_id is not None

        answer = client.disputes.respond(
            "entity",
            opened.dispute_id,
            "REJECT",
            {
                "currency": opened.currency,
                "notes": "Delivered and signed for",
                "files": [file.image_id],
            },
        )
    assert answer["disputeEventId"] == "55333abc422"
    assert [request.method for request in requests] == ["POST", "POST"]
    assert requests[1].url.raw_path.endswith(
        b"/entities/entity/disputes/FRI3dJoEHQ%2Ff8gaGUi86So4F8AQiznNgxWZFLvDJVxhBU3tq0kzakLH6wWpM%2BLlc/REJECT"
    )
    assert json.loads(requests[1].content) == {
        "currency": "EUR",
        "notes": "Delivered and signed for",
        "files": [IMAGE_CALLBACK["Callback"]["ImageId"]],
    }

    result = deliver(ACTION_CALLBACK)
    assert isinstance(result, DisputeActionResult)
    assert (result.dispute_id, result.result) == (opened.dispute_id, "Success")

    closed = deliver(
        {
            **CHARGEBACK,
            "Chargeback": {
                **CHARGEBACK["Chargeback"],
                "DisputeId": DISPUTE_ID,
                "ChargebackStatusCategory": "cancelled",
                "DisputeUnifiedStatusCode": "FC-CLSD-MF",
            },
        }
    )
    assert closed.dispute_id == opened.dispute_id
    assert closed.status_category is StatusCategory.CANCELLED
    assert DISPUTE_STATUSES[closed.status_code] == "First Chargeback is closed in merchant favour"
