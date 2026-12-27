"""Dispute events: pre-chargeback alerts, retrieval requests, chargebacks, and the results of dispute actions.

Check an event with :func:`nuvei.verify_event_webhook` before you parse it.
"""

from __future__ import annotations

import json
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from decimal import Decimal
from enum import Enum
from types import MappingProxyType
from typing import Any, NoReturn, Union

from ._dispute_codes import ALERT_DECISIONS, DISPUTE_STATUSES, REASON_CODE_ROWS
from .exceptions import ValidationError

__all__ = [
    "ALERT_DECISIONS",
    "DISPUTE_STATUSES",
    "REASON_CODES",
    "AlertEvent",
    "ChargebackEvent",
    "DisputeActionResult",
    "DisputeEvent",
    "DisputeFileResult",
    "RdrEvent",
    "ReasonCategory",
    "ReasonCode",
    "StatusCategory",
    "find_reason_code",
    "parse_dispute_event",
]


class StatusCategory(str, Enum):
    """Where a chargeback stands, as Nuvei reports it in ``ChargebackStatusCategory``."""

    REGULAR = "Regular"
    CANCELLED = "cancelled"
    DUPLICATE = "Duplicate"
    RDR_REFUND = "RDR-Refund"
    SOFT_CHARGEBACK = "Soft_CB"


class ReasonCategory(str, Enum):
    """The group a reason code belongs to. The card schemes name these groups differently."""

    FRAUD = "fraud"
    AUTHORIZATION = "authorization"
    PROCESSING = "processing"
    CONSUMER = "consumer"
    RETRIEVAL = "retrieval"
    RETRIEVAL_UNANSWERED = "retrieval_unanswered"


@dataclass(frozen=True)
class ReasonCode:
    """Why the cardholder or the issuer disputes a payment."""

    scheme: str
    code: str
    category: ReasonCategory
    description: str


REASON_CODES: Mapping[str, ReasonCode] = MappingProxyType(
    {
        code: ReasonCode(scheme, code, ReasonCategory(category), description)
        for scheme, code, category, description in REASON_CODE_ROWS
    }
)


def find_reason_code(reason: str | None) -> ReasonCode | None:
    """Look up a reason such as ``"10.4"`` or ``"10.4 - Other Fraud-Card Absent Environment"``.

    Returns *None* for a code that is not in Nuvei's tables.
    """
    words = reason.split() if isinstance(reason, str) else []
    return REASON_CODES.get(words[0].rstrip(":").upper()) if words else None


@dataclass(frozen=True)
class _Event:
    event_type: str
    correlation_id: str | None
    event_date: str | None
    client_id: str | None
    raw: dict[str, Any] = field(repr=False)


@dataclass(frozen=True)
class ChargebackEvent(_Event):
    """A new or updated chargeback, or a retrieval request.

    ``status_category`` is *None* if Nuvei sent none, or one this version does not know: see ``raw``.
    Dates are kept as Nuvei wrote them, because it uses more than one format.
    """

    is_retrieval: bool
    status_category: StatusCategory | None
    status: str | None
    status_code: str | None
    amount: Decimal | None
    currency: str | None
    reported_amount: Decimal | None
    reported_currency: str | None
    reason: str | None
    reason_code: ReasonCode | None
    chargeback_date: str | None
    due_date: str | None
    dispute_id: str | None
    dispute_event_id: str | None
    transaction_id: str | None
    client_unique_id: str | None
    arn: str | None


@dataclass(frozen=True)
class AlertEvent(_Event):
    """An Ethoca alert, sent before a chargeback.

    ``is_external`` means Nuvei did not process the payment. Only those are answered with
    ``client.disputes.pre_dispute_decision``, and their ``transaction_id`` is *None*.
    """

    is_external: bool
    ethoca_id: str | None
    alert_type: str | None
    alert_received_date: str | None
    amount: Decimal | None
    currency: str | None
    decision: str | None
    refunded: bool | None
    refund_transaction_id: str | None
    transaction_id: str | None
    scheme_transaction_id: str | None
    client_unique_id: str | None
    arn: str | None
    auth_code: str | None
    reason_code: ReasonCode | None


@dataclass(frozen=True)
class RdrEvent(_Event):
    """A finished Rapid Dispute Resolution case for a payment Nuvei did not process. Needs no answer."""

    status: str | None
    case_id: str | None
    amount: Decimal | None
    currency: str | None
    reason_code: ReasonCode | None
    arn: str | None
    auth_code: str | None


@dataclass(frozen=True)
class DisputeActionResult(_Event):
    """The result of a REST 2.0 dispute action."""

    dispute_id: str | None
    result: str | None


@dataclass(frozen=True)
class DisputeFileResult(_Event):
    """The result of a REST 2.0 file upload. ``image_id`` goes in the ``files`` of a dispute action."""

    upload_correlation_id: str | None
    image_id: str | None
    result: str | None


DisputeEvent = Union[ChargebackEvent, AlertEvent, RdrEvent, DisputeActionResult, DisputeFileResult]


class _Fields:
    """Reads one JSON object. Nuvei changes the case of its field names between events."""

    def __init__(self, data: Any, name: str) -> None:
        if data is not None and not isinstance(data, dict):
            raise ValidationError(f"{name} is not an object")
        self._data = {str(key).strip().lower(): value for key, value in (data or {}).items()}

    def __contains__(self, name: str) -> bool:
        return name.lower() in self._data

    def section(self, name: str) -> _Fields:
        return _Fields(self._data.get(name.lower()), name)

    def text(self, *names: str) -> str | None:
        """Return the first of *names* that has a value."""
        for name in names:
            value = self._data.get(name.lower())
            if isinstance(value, (dict, list, bool)):
                raise ValidationError(f"{name} is not text")
            if value is not None and str(value).strip():
                return str(value).strip()
        return None

    def amount(self, name: str) -> Decimal | None:
        text = self.text(name)
        try:
            value = None if text is None else Decimal(text)
        except ArithmeticError:
            raise ValidationError(f"{name} is not a number") from None
        if value is not None and not value.is_finite():
            raise ValidationError(f"{name} is not a finite number")
        return value

    def flag(self, name: str) -> bool | None:
        value = self._data.get(name.lower())
        if value is None or isinstance(value, bool):
            return value
        return {"true": True, "false": False}.get(str(value).strip().lower())


def _refuse_constant(name: str) -> NoReturn:
    raise ValueError(f"{name} is not JSON")


def parse_dispute_event(body: bytes | str) -> DisputeEvent | None:
    """Parse a Control Panel event about a dispute.

    Returns *None* for an event about something else, such as an instant settlement.

    Args:
        body: The raw request body, already checked with ``verify_event_webhook``.

    Raises:
        ValidationError: If the body is not an event Nuvei documents. The message holds no values from it.
    """
    try:
        data = json.loads(body, parse_float=Decimal, parse_constant=_refuse_constant)
    except (TypeError, ValueError, ArithmeticError, RecursionError):
        data = None
    if not isinstance(data, dict):
        raise ValidationError("The event is not a JSON object")

    event = _Fields(data, "event")
    event_type = event.text("EventType")
    if event_type is None:
        raise ValidationError("The event has no EventType")
    parse = _PARSERS.get(event_type.lower())
    if parse is None:
        return None
    common = {
        "event_type": event_type,
        "correlation_id": event.text("EventCorrelationId"),
        "event_date": event.text("EventDateUTC", "EventDate"),
        "client_id": event.text("ClientId"),
        "raw": data,
    }
    return parse(event, common)


def _required(event: _Fields, name: str) -> _Fields:
    if name not in event:
        raise ValidationError(f"The event has no {name}")
    return event.section(name)


def _status_category(text: str | None) -> StatusCategory | None:
    # Nuvei's guides write both "cancelled" and "Canceled".
    wanted = (text or "").lower().replace("canceled", "cancelled")
    return next((item for item in StatusCategory if item.value.lower() == wanted), None)


def _chargeback(event: _Fields, common: dict[str, Any]) -> ChargebackEvent:
    details, payment = _required(event, "Chargeback"), event.section("TransactionDetails")
    reason = details.text("ChargebackReason")
    return ChargebackEvent(
        **common,
        is_retrieval=(details.text("Type") or "").lower() == "retrieval",
        status_category=_status_category(details.text("ChargebackStatusCategory", "StatusCategory")),
        status=details.text("Status"),
        status_code=details.text("DisputeUnifiedStatusCode"),
        amount=details.amount("Amount"),
        currency=details.text("Currency"),
        reported_amount=details.amount("ReportedAmount"),
        reported_currency=details.text("ReportedCurrency"),
        reason=reason,
        reason_code=find_reason_code(reason),
        chargeback_date=details.text("Date"),
        due_date=details.text("DisputeDueDate"),
        dispute_id=details.text("DisputeId"),
        dispute_event_id=details.text("DisputeEventId"),
        transaction_id=payment.text("TransactionId"),
        client_unique_id=payment.text("ClientUniqueId"),
        arn=payment.text("Arn"),
    )


def _alert(event: _Fields, common: dict[str, Any], *, is_external: bool) -> AlertEvent:
    details, payment = _required(event, "Alert"), event.section("TransactionDetails")
    refund_id = details.text("RefundTransactionId")
    return AlertEvent(
        **common,
        is_external=is_external,
        ethoca_id=details.text("EthocaId"),
        alert_type=details.text("AlertType"),
        alert_received_date=details.text("AlertReceivedDate"),
        amount=details.amount("ChargebackAmount" if is_external else "Amount"),
        currency=details.text("ChargebackCurrency" if is_external else "Currency"),
        decision=details.text("Decision"),
        refunded=details.flag("Refunded"),
        refund_transaction_id=None if refund_id == "0" else refund_id,
        transaction_id=None if is_external else payment.text("TransactionId"),
        scheme_transaction_id=(payment if is_external else details).text("TransactionId"),
        client_unique_id=payment.text("ClientUniqueId"),
        arn=details.text("Arn"),
        auth_code=payment.text("AuthCode"),
        reason_code=find_reason_code(payment.text("ChargebackReasonCode")),
    )


def _nuvei_alert(event: _Fields, common: dict[str, Any]) -> AlertEvent:
    return _alert(event, common, is_external=False)


def _external_alert(event: _Fields, common: dict[str, Any]) -> AlertEvent:
    return _alert(event, common, is_external=True)


def _rdr(event: _Fields, common: dict[str, Any]) -> RdrEvent:
    details, payment = _required(event, "RDREvent"), event.section("TransactionDetails")
    return RdrEvent(
        **common,
        status=details.text("Status"),
        case_id=details.text("CaseId"),
        amount=details.amount("ReportedAmount"),
        currency=details.text("ReportedCurrency"),
        reason_code=find_reason_code(details.text("ChargebackReasonCode")),
        arn=payment.text("Arn"),
        auth_code=payment.text("AuthCode"),
    )


def _action_result(event: _Fields, common: dict[str, Any]) -> DisputeActionResult:
    return DisputeActionResult(**common, dispute_id=event.text("DisputeId"), result=event.text("Result"))


def _file_result(event: _Fields, common: dict[str, Any]) -> DisputeFileResult:
    details = _required(event, "Callback")
    return DisputeFileResult(
        **common,
        upload_correlation_id=details.text("CorrelationId"),
        image_id=details.text("ImageId"),
        result=details.text("Result"),
    )


_PARSERS: dict[str, Callable[[_Fields, dict[str, Any]], DisputeEvent]] = {
    "chargeback": _chargeback,
    "pre-chargeback alert": _nuvei_alert,
    "ethoca external alert": _external_alert,
    "rdr external alert": _rdr,
    "dispute api callback": _action_result,
    "dispute api image callback": _file_result,
}
