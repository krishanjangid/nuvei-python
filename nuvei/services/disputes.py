"""Pre-chargeback alerts — ``/preDisputeDecision``."""

from __future__ import annotations

from typing import Any

from .._endpoint import Endpoint, ResultT, Service

PRE_DISPUTE_DECISION = Endpoint(
    "preDisputeDecision",
    [
        "merchantId",
        "merchantSiteId",
        "decisionDetails.decisionDescription",
        "timeStamp",
        "secretKey",
    ],
)


class DisputeService(Service[ResultT]):
    """Answers to alerts sent before a chargeback."""

    def pre_dispute_decision(self, **kwargs: Any) -> ResultT:
        """Answer an Ethoca alert for a transaction Nuvei did not process (``/preDisputeDecision``).

        Ethoca's own verdict is in ``result.status`` of the response.

        Required kwargs:
            alertDetails (correlationId, alertReceivedDate),
            decisionDetails (decisionDescription, refundIndicator)
        """
        return self._send(PRE_DISPUTE_DECISION, kwargs)
