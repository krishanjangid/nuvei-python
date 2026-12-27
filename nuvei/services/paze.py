"""Paze — ``/getClientInfo``."""

from __future__ import annotations

from .._endpoint import Endpoint, ResultT, Service

# Only in https://docs.nuvei.com/documentation/digital-wallets/paze/, not in the API reference.
GET_CLIENT_INFO = Endpoint("getClientInfo", read_only=True)


class PazeService(Service[ResultT]):
    """What the Paze button needs from the server."""

    def get_client_info(self, session_token: str) -> ResultT:
        """Get the ``id``, ``name`` and ``profileId`` to start Paze with (``/getClientInfo``).

        They are in ``paze`` of the response.

        Args:
            session_token: The session token from ``openOrder`` or ``getSessionToken``.
        """
        return self._send(GET_CLIENT_INFO, {"sessionToken": session_token})
