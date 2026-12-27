"""Authentication service — ``/getSessionToken``."""

from __future__ import annotations

from typing import Any

from .._endpoint import Endpoint, ResultT, Service

SESSION_TOKEN_CHECKSUM_FIELDS = [
    "merchantId",
    "merchantSiteId",
    "clientRequestId",
    "timeStamp",
    "secretKey",
]

GET_SESSION_TOKEN = Endpoint("getSessionToken", SESSION_TOKEN_CHECKSUM_FIELDS)


class AuthenticationService(Service[ResultT]):
    """Authentication operations."""

    def get_session_token(self, **kwargs: Any) -> ResultT:
        """Obtain a ``sessionToken`` (valid for 10 minutes).

        All keyword arguments are merged into the request body, allowing you
        to pass ``clientUniqueId`` or other optional fields.

        Returns the full API response dict which includes ``sessionToken``.
        """
        return self._send(GET_SESSION_TOKEN, kwargs)


AsyncAuthenticationService = AuthenticationService
