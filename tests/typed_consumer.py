"""Code that uses the REST 1.0 client with types. CI runs ``mypy --strict`` on it; nothing here is called.

Each ``type: ignore`` marks a mistake that mypy must find: strict mode reports the ones that are not needed.
"""

from __future__ import annotations

import os
from decimal import Decimal
from typing import cast

import httpx

from nuvei import AsyncNuvei, Nuvei, is_approved
from nuvei.types import (
    BillingAddress,
    OpenOrderRequest,
    PaymentRequest,
    PaymentResponse,
    RefundTransactionRequest,
)

ADDRESS: BillingAddress = {"country": "US", "email": "jane@example.com"}


def pay(client: Nuvei, token: str) -> str:
    request: PaymentRequest = {
        "sessionToken": token,
        "amount": Decimal("10.00"),
        "currency": "USD",
        "clientUniqueId": "order-1",
        "paymentOption": {"card": {"ccTempToken": "temporary-token", "cardHolderName": "Jane Smith"}},
        "billingAddress": ADDRESS,
        "deviceDetails": {"ipAddress": "192.0.2.1"},
    }
    answer = client.payments.payment(**request)
    response = cast(PaymentResponse, answer)
    card = response["paymentOption"]["card"]
    return card["last4Digits"] if is_approved(answer) else response["gwErrorReason"]


def refund(client: Nuvei, payment: PaymentResponse) -> None:
    request: RefundTransactionRequest = {
        "clientUniqueId": "refund-1",
        "amount": "10.00",
        "currency": "USD",
        "relatedTransactionId": payment["transactionId"],
    }
    client.financial.refund_transaction(**request)


async def open_order(client: AsyncNuvei) -> str:
    request: OpenOrderRequest = {"amount": "10.00", "currency": "USD", "billingAddress": ADDRESS}
    order = await client.orders.open_order(**request, newField="not in the types yet")
    return str(order["sessionToken"])


def mistakes(client: Nuvei) -> None:
    Nuvei("id", "site", "secret", "test", max_retry=1)  # type: ignore[call-arg]
    AsyncNuvei("id", "site", "secret", "test", http_client=httpx.Client())  # type: ignore[arg-type]
    address: BillingAddress = {"countryIso": "US"}  # type: ignore[typeddict-unknown-key]
    order: OpenOrderRequest = {"amount": 10.0, "currency": "USD"}  # type: ignore[typeddict-item]
    payment: PaymentRequest = {"amount": "10.00", "currency": "USD"}  # type: ignore[typeddict-item]
    client.payments.payment(**payment, order=order, address=address)


def main() -> None:
    with Nuvei(os.environ["ID"], os.environ["SITE"], os.environ["KEY"], "test", timeout=10, max_retries=2) as client:
        pay(client, str(client.get_session_token()["sessionToken"]))
