"""Card operations — ``/cardTokenization``, ``/getCardDetails``."""

from __future__ import annotations

from typing import Any

from .._endpoint import Endpoint, ResultT, Service

CARD_TOKENIZATION_CHECKSUM_FIELDS = [
    "merchantId",
    "merchantSiteId",
    "clientRequestId",
    "timeStamp",
    "secretKey",
]

CARD_TOKENIZATION = Endpoint("cardTokenization", credentials=False)
GET_CARD_DETAILS = Endpoint("getCardDetails", read_only=True)


class CardOperationsService(Service[ResultT]):
    """Card operation endpoints."""

    def card_tokenization(self, **kwargs: Any) -> ResultT:
        """Tokenize a credit card (``/cardTokenization``).

        Stores card details and returns a temporary token that can be used
        in subsequent payment requests.

        Required kwargs:
            sessionToken, cardData (object with cardNumber, cardHolderName,
            expirationMonth, expirationYear, CVV)
        """
        return self._send(CARD_TOKENIZATION, kwargs)

    def get_card_details(self, **kwargs: Any) -> ResultT:
        """Retrieve card details by BIN (``/getCardDetails``).

        Returns card brand, type (credit/debit), issuing country, and whether
        the card supports 3D Secure. Useful for co-badged card detection.

        Required kwargs:
            sessionToken, cardNumber (first 6-8 digits, i.e. BIN)
        """
        return self._send(GET_CARD_DETAILS, kwargs)


AsyncCardOperationsService = CardOperationsService
