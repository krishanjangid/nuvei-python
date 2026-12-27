"""Tests for webhook/DMN verification."""

from __future__ import annotations

import hashlib
from typing import Any
from urllib.parse import parse_qs

import pytest

from nuvei.exceptions import ChecksumError, ConfigurationError
from nuvei.webhook import (
    verify_event_webhook,
    verify_subscription_webhook,
    verify_webhook,
    verify_webhook_generic,
    verify_withdrawal_webhook,
)

# Worked example published by Nuvei, including the digest:
# https://docs.nuvei.com/documentation/integration/webhooks/payment-dmns
SECRET = "AJHFH9349JASFJHADJ9834"
DIGEST = "38bf02c7d1995290e41a90ac90c15b6d0d5063e291248bb69cdd2b31261bfb86"
DMN = {
    "totalAmount": "115",
    "currency": "USD",
    "responseTimeStamp": "2020-11-13.13:22:34",
    "PPP_TransactionID": "3453459",
    "Status": "APPROVED",
    "productId": "Your Product",
    "advanceResponseChecksum": DIGEST,
}


def verify(params: Any, secret: str = SECRET, **options: Any) -> bool:
    return verify_webhook(params, secret, raise_on_failure=False, **options)


def renamed(old: str, new: str) -> dict[str, str]:
    return {new if key == old else key: value for key, value in DMN.items()}


class TestAccepted:
    def test_nuvei_published_example(self):
        assert verify_webhook(DMN, SECRET) is True

    @pytest.mark.parametrize("spelling", ["ppp_TransactionID", "PPP_TransactionId", "ppp_transactionid"])
    def test_transaction_id_spellings(self, spelling):
        assert verify(renamed("PPP_TransactionID", spelling)) is True

    def test_parse_qs_lists(self):
        query = (
            "totalAmount=115&currency=USD&responseTimeStamp=2020-11-13.13%3A22%3A34&PPP_TransactionId=3453459"
            f"&Status=APPROVED&productId=Your+Product&advanceResponseChecksum={DIGEST}"
        )
        assert verify(parse_qs(query)) is True

    def test_undecoded_plus_in_product_id(self):
        assert verify({**DMN, "productId": "Your+Product"}) is True

    def test_literal_plus_in_product_id(self):
        text = SECRET + "115USD2020-11-13.13:22:343453459APPROVEDA+B"
        digest = hashlib.sha256(text.encode()).hexdigest()
        assert verify({**DMN, "productId": "A+B", "advanceResponseChecksum": digest}) is True

    def test_digest_case_and_whitespace(self):
        assert verify({**DMN, "advanceResponseChecksum": f" {DIGEST.upper()}\n"}) is True

    def test_integer_values(self):
        assert verify({**DMN, "totalAmount": 115, "PPP_TransactionID": 3453459}) is True

    @pytest.mark.parametrize("empty", [{"productId": ""}, {"productId": None}, {"productId": []}, {}])
    def test_absent_value_counts_as_empty(self, empty):
        params = {key: value for key, value in DMN.items() if key != "productId"}
        digest = hashlib.sha256((SECRET + "115USD2020-11-13.13:22:343453459APPROVED").encode()).hexdigest()
        assert verify({**params, **empty, "advanceResponseChecksum": digest}) is True

    def test_md5(self):
        text = SECRET + "115USD2020-11-13.13:22:343453459APPROVEDYour Product"
        params = {**DMN, "advanceResponseChecksum": hashlib.md5(text.encode()).hexdigest()}
        assert verify(params, algorithm="md5") is True
        assert verify(params) is False


class TestRejected:
    @pytest.mark.parametrize("field", [key for key in DMN if key != "advanceResponseChecksum"])
    def test_tampered_value(self, field):
        assert verify({**DMN, field: "tampered"}) is False

    def test_wrong_secret(self):
        assert verify(DMN, "other") is False

    @pytest.mark.parametrize(
        "extra",
        [
            {"Status": ["APPROVED", "DECLINED"]},
            {"status": "DECLINED"},
            {"ppp_TransactionID": "999"},
            {"advanceresponsechecksum": "0" * 64},
        ],
    )
    def test_conflicting_duplicates(self, extra):
        """Otherwise the handler could read a value the checksum does not cover."""
        assert verify({**DMN, **extra}) is False

    @pytest.mark.parametrize(
        "digest",
        ["", None, "é" * 64, "z" * 64, DIGEST[:-1], DIGEST + "0", b"0" * 64, {"a": 1}, [], [DIGEST, "0" * 64], 0],
    )
    def test_malformed_digest(self, digest):
        assert verify({**DMN, "advanceResponseChecksum": digest}) is False

    @pytest.mark.parametrize("value", [{"a": 1}, b"115", ["115", {}], object(), "\ud800"])
    def test_malformed_value(self, value):
        assert verify({**DMN, "totalAmount": value}) is False

    @pytest.mark.parametrize("params", [None, [], "totalAmount=115", {}, {1: "x"}])
    def test_malformed_params(self, params):
        assert verify(params) is False


class TestRaising:
    def test_mismatch(self):
        with pytest.raises(ChecksumError, match="verification failed"):
            verify_webhook(DMN, "other")

    def test_missing_checksum(self):
        with pytest.raises(ChecksumError, match="No advanceResponseChecksum"):
            verify_webhook({}, SECRET)

    @pytest.mark.parametrize("params", [DMN, {}])
    def test_unknown_algorithm(self, params):
        with pytest.raises(ConfigurationError, match="sha1"):
            verify(params, algorithm="sha1")


class TestVerifyWebhookGeneric:
    PARAMS = {"a": "1", "b": "2"}

    @pytest.mark.parametrize(("position", "text"), [("prefix", "key12"), ("suffix", "12key")])
    def test_secret_position(self, position, text):
        params = {**self.PARAMS, "cs": hashlib.sha256(text.encode()).hexdigest()}
        assert verify_webhook_generic(params, "key", ["a", "b"], checksum_param="cs", secret_position=position) is True

    def test_names_are_matched_exactly(self):
        params = {**self.PARAMS, "A": "other", "cs": hashlib.sha256(b"key12").hexdigest()}
        assert verify_webhook_generic(params, "key", ["a", "b"], checksum_param="cs") is True

    def test_mismatch(self):
        params = {**self.PARAMS, "cs": "0" * 64}
        assert verify_webhook_generic(params, "key", ["a"], checksum_param="cs", raise_on_failure=False) is False
        with pytest.raises(ChecksumError, match="verification failed"):
            verify_webhook_generic(params, "key", ["a"], checksum_param="cs")

    def test_missing_checksum(self):
        with pytest.raises(ChecksumError, match="No cs found"):
            verify_webhook_generic(self.PARAMS, "key", ["a"], checksum_param="cs")

    def test_unknown_secret_position(self):
        with pytest.raises(ConfigurationError, match="sufix"):
            verify_webhook_generic(self.PARAMS, "key", ["a"], secret_position="sufix", raise_on_failure=False)


class TestVerifyEventWebhook:
    # Nuvei's worked example, with the page's curly quotes and long dash typed as plain characters:
    # https://docs.nuvei.com/documentation/integration/webhooks/control-panel
    SECRET = "DlgOtMNE0DhcJelIQLzc1PN0zcEqugkplNRTeYorjRDgAX0aM4rab7BT9OVF2iuY"
    DIGEST = "2729122933fb1f3296c590a630520a96443ab01fdc35c9885aab3855fa0677c6"
    BODY = (
        b'{"ClientId":151999723,"ClientName": "Test Client","EventType":"Chargeback",'
        b'"EventDateUTC":"2022-05-18T08:21:23.3749665Z","EventCorrelationId":"0bd473cb-093b-4540-971b-6f0773be755b",'
        b'"Chargeback":{"Date":"09/04/2018 10:37:17","StatusCategory":"Regular","Type":"Chargeback","Status":null,'
        b'"Amount":10.25,"Currency":"eur","ChargebackReason":"10.4 - Other Fraud-Card Absent Environment",'
        b'"ReasonMessage":"Other Fraud-Card Absent Environment","DisputeDueDate":null},'
        b'"TransactionDetails":{"TransactionId":382511946222,"TransactionDate":"09/01/2018 10:37:17",'
        b'"ClientUniqueId":null,"AcquirerName":"Demo Bank","MaskedCardNumber":"1***********1234",'
        b'"Arn":"05295314304000000000456"}}'
    )

    def test_nuvei_published_example(self):
        assert verify_event_webhook(self.BODY, self.DIGEST, self.SECRET) is True
        assert verify_event_webhook(self.BODY.decode(), f" {self.DIGEST.upper()} ", self.SECRET) is True

    def test_changed_body_or_secret(self):
        assert verify_event_webhook(self.BODY.replace(b"10.25", b"10.26"), self.DIGEST, self.SECRET) is False
        assert verify_event_webhook(self.BODY.replace(b": ", b":"), self.DIGEST, self.SECRET) is False
        assert verify_event_webhook(self.BODY, self.DIGEST, "other") is False

    @pytest.mark.parametrize("checksum", [None, "", "é" * 64, DIGEST[:-1], DIGEST + "0", DIGEST.encode(), [DIGEST], 0])
    def test_malformed_checksum(self, checksum):
        assert verify_event_webhook(self.BODY, checksum, self.SECRET) is False

    @pytest.mark.parametrize("body", [None, {}, [], 5, "\ud800", b""])
    def test_malformed_body(self, body):
        assert verify_event_webhook(body, self.DIGEST, self.SECRET) is False


class TestVerifySubscriptionWebhook:
    # Shortened from the example in Nuvei's guide, which hides its secret: the values in order, then the secret.
    # https://docs.nuvei.com/documentation/features/subscription-rebilling/
    SIGNED = "subscription1111112222223333331111111123123ACTIVERebilling Plan4****11114E+K4R18rBm=United Kingdom"
    BODY = (
        "dmnType=subscription&merchant_id=111111222222333333&merchant_site_id=1111111&subscriptionId=123123"
        "&subscriptionState=ACTIVE&productName=Rebilling+Plan&cardNumber=4****1111&uniqueCC=4E%2BK4R18rBm%3D"
        "&customField1=&country=United%20Kingdom"
    )
    CHECKSUM = hashlib.sha256((SIGNED + SECRET).encode()).hexdigest()

    @pytest.mark.parametrize(
        "body",
        [
            f"{BODY}&responsechecksum={CHECKSUM}",
            f"responsechecksum={CHECKSUM.upper()}&{BODY}",
            f"{BODY}&responsechecksum={CHECKSUM}".encode(),
        ],
    )
    def test_valid(self, body):
        assert verify_subscription_webhook(body, SECRET) is True
        assert verify_subscription_webhook(body, "other") is False
        assert verify_subscription_webhook(body, SECRET, algorithm="md5") is False

    def test_md5(self):
        checksum = hashlib.md5((self.SIGNED + SECRET).encode()).hexdigest()
        assert verify_subscription_webhook(f"{self.BODY}&responsechecksum={checksum}", SECRET, algorithm="md5") is True

    @pytest.mark.parametrize(
        "body",
        [
            f"{BODY.replace('ACTIVE', 'INACTIVE')}&responsechecksum={CHECKSUM}",
            f"{BODY}&extra=1&responsechecksum={CHECKSUM}",
            f"{BODY}&responsechecksum={CHECKSUM}&responsechecksum={CHECKSUM}",
            f"{BODY}&checksum={CHECKSUM}",
            BODY,
            "",
            b"\xff",
            "a=%FF&responsechecksum=" + CHECKSUM,
            None,
            5,
            {"responsechecksum": CHECKSUM},
        ],
    )
    def test_refused(self, body):
        assert verify_subscription_webhook(body, SECRET) is False


@pytest.mark.parametrize("secret", ["", "  ", None])
def test_empty_secret_is_refused(secret):
    """Anyone could sign a webhook for a server whose secret is missing."""
    forged = hashlib.sha256(b"115USD2020-11-13.13:22:343453459APPROVEDYour Product").hexdigest()
    calls = [
        lambda: verify_webhook({**DMN, "advanceResponseChecksum": forged}, secret, raise_on_failure=False),
        lambda: verify_webhook_generic({"cs": "0" * 64}, secret, [], checksum_param="cs", raise_on_failure=False),
        lambda: verify_event_webhook(b"{}", hashlib.sha256(b"{}").hexdigest(), secret),
        lambda: verify_subscription_webhook(f"a=b&responsechecksum={hashlib.sha256(b'b').hexdigest()}", secret),
    ]
    for call in calls:
        with pytest.raises(ConfigurationError, match="empty"):
            call()


class TestVerifyWithdrawalWebhook:
    # From the example in Nuvei's guide, which has no digest: name=value in the order sent, then the secret.
    SIGNED = (
        "wdRequestId=67655508wdRequestStatus=ApprovedfirstName=JOHN MIKEnameOnCard=John Mike=DoecardNumber=5****1111"
        "uniqueCC=XBpC+YLnKQ=message=amount=10.00"
    )
    BODY = (
        "wdRequestId=67655508&wdRequestStatus=Approved&firstName=JOHN+MIKE&nameOnCard=John%20Mike%3DDoe"
        "&cardNumber=5****1111&uniqueCC=XBpC%2BYLnKQ%3D&message=&amount=10.00"
    )
    CHECKSUM = hashlib.sha256((SIGNED + SECRET).encode()).hexdigest()

    @pytest.mark.parametrize(
        "body",
        [
            f"{BODY}&checksum={CHECKSUM}",
            f"checksum={CHECKSUM.upper()}&{BODY}",
            f"{BODY}&checksum={CHECKSUM}".encode(),
        ],
    )
    def test_valid(self, body):
        assert verify_withdrawal_webhook(body, SECRET) is True
        assert verify_withdrawal_webhook(body, "other") is False

    @pytest.mark.parametrize(
        "body",
        [
            f"{BODY.replace('Approved', 'Declined')}&checksum={CHECKSUM}",
            f"{BODY.replace('message=&', '')}&checksum={CHECKSUM}",
            f"{BODY}&extra=1&checksum={CHECKSUM}",
            f"amount=10.00&{BODY.replace('&amount=10.00', '')}&checksum={CHECKSUM}",
            f"{BODY}&checksum={CHECKSUM}&checksum={CHECKSUM}",
            BODY,
            "",
            b"\xff",
            "a=%FF&checksum=" + CHECKSUM,
            "a=\ud800&checksum=" + CHECKSUM,
            None,
            5,
            {"checksum": CHECKSUM},
        ],
    )
    def test_refused(self, body):
        assert verify_withdrawal_webhook(body, SECRET) is False

    def test_empty_secret(self):
        with pytest.raises(ConfigurationError):
            verify_withdrawal_webhook(self.BODY, " ")
