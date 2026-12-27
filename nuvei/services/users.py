"""User management — ``/createUser``, ``/updateUser``, ``/getUserDetails``."""

from __future__ import annotations

from typing import Any

from .._endpoint import Endpoint, ResultT, Service

USER_CHECKSUM_FIELDS = [
    "merchantId",
    "merchantSiteId",
    "userTokenId",
    "clientRequestId",
    "firstName",
    "lastName",
    "address",
    "state",
    "city",
    "zip",
    "countryCode",
    "phone",
    "locale",
    "email",
    "county",
    "timeStamp",
    "secretKey",
]

GET_USER_CHECKSUM_FIELDS = [
    "merchantId",
    "merchantSiteId",
    "userTokenId",
    "clientRequestId",
    "timeStamp",
    "secretKey",
]

CREATE_USER = Endpoint("createUser", USER_CHECKSUM_FIELDS)
UPDATE_USER = Endpoint("updateUser", USER_CHECKSUM_FIELDS)
GET_USER_DETAILS = Endpoint("getUserDetails", GET_USER_CHECKSUM_FIELDS, read_only=True)


class UserService(Service[ResultT]):
    """User management operations."""

    def create_user(self, **kwargs: Any) -> ResultT:
        """Register a new user in the Nuvei system (``/createUser``).

        Required kwargs:
            userTokenId, countryCode
        Optional:
            firstName, lastName, address, state, city, zip, phone,
            locale, email, dateOfBirth, county
        """
        return self._send(CREATE_USER, kwargs)

    def update_user(self, **kwargs: Any) -> ResultT:
        """Update an existing user's details (``/updateUser``).

        Required kwargs:
            userTokenId
        Optional:
            Any fields from ``create_user`` that need updating.
        """
        return self._send(UPDATE_USER, kwargs)

    def get_user_details(self, **kwargs: Any) -> ResultT:
        """Retrieve a user's stored details (``/getUserDetails``).

        Required kwargs:
            userTokenId
        """
        return self._send(GET_USER_DETAILS, kwargs)


AsyncUserService = UserService
