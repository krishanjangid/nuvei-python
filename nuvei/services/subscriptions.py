"""Subscription / rebilling management.

Plan endpoints: ``/createPlan``, ``/editPlan``, ``/getPlansList``.
Subscription endpoints: ``/createSubscription``, ``/editSubscription``,
``/cancelSubscription``, ``/getSubscriptionsList``.
Legacy: ``/getSubscriptionPlans``.

Nuvei subscriptions support two modes:
  - **Automatic**: Nuvei processes payments on schedule and notifies the merchant.
  - **Manual**: The merchant triggers each rebilling via API.
"""

from __future__ import annotations

import warnings
from typing import Any

from .._endpoint import Endpoint, ResultT, Service
from ..exceptions import ValidationError

CREATE_PLAN_CHECKSUM_FIELDS = [
    "merchantId",
    "merchantSiteId",
    "name",
    "initialAmount",
    "recurringAmount",
    "currency",
    "timeStamp",
    "secretKey",
]

EDIT_PLAN_CHECKSUM_FIELDS = [
    "merchantId",
    "merchantSiteId",
    "planId",
    "initialAmount",
    "recurringAmount",
    "currency",
    "timeStamp",
    "secretKey",
]

GET_PLANS_LIST_CHECKSUM_FIELDS = [
    "merchantId",
    "merchantSiteId",
    "planIds",
    "currency",
    "planStatus",
    "timeStamp",
    "secretKey",
]

CREATE_SUBSCRIPTION_CHECKSUM_FIELDS = [
    "merchantId",
    "merchantSiteId",
    "userTokenId",
    "planId",
    "userPaymentOptionId",
    "initialAmount",
    "recurringAmount",
    "currency",
    "timeStamp",
    "secretKey",
]

EDIT_SUBSCRIPTION_CHECKSUM_FIELDS = [
    "merchantId",
    "merchantSiteId",
    "subscriptionId",
    "userPaymentOptionId",
    "recurringAmount",
    "currency",
    "timeStamp",
    "secretKey",
]

CANCEL_SUBSCRIPTION_CHECKSUM_FIELDS = [
    "merchantId",
    "merchantSiteId",
    "subscriptionId",
    "timeStamp",
    "secretKey",
]

GET_SUBSCRIPTIONS_LIST_CHECKSUM_FIELDS = [
    "merchantId",
    "merchantSiteId",
    "userTokenId",
    "planIds",
    "subscriptionIds",
    "subscriptionStatuses",
    "timeStamp",
    "secretKey",
]

GET_SUBSCRIPTION_PLANS_CHECKSUM_FIELDS = [
    "merchantId",
    "merchantSiteId",
    "clientRequestId",
    "timeStamp",
    "secretKey",
]

CREATE_PLAN = Endpoint("createPlan", CREATE_PLAN_CHECKSUM_FIELDS)
EDIT_PLAN = Endpoint("editPlan", EDIT_PLAN_CHECKSUM_FIELDS)
GET_PLANS_LIST = Endpoint("getPlansList", GET_PLANS_LIST_CHECKSUM_FIELDS, read_only=True)
CREATE_SUBSCRIPTION = Endpoint("createSubscription", CREATE_SUBSCRIPTION_CHECKSUM_FIELDS)
EDIT_SUBSCRIPTION = Endpoint("editSubscription", EDIT_SUBSCRIPTION_CHECKSUM_FIELDS)
CANCEL_SUBSCRIPTION = Endpoint("cancelSubscription", CANCEL_SUBSCRIPTION_CHECKSUM_FIELDS)
GET_SUBSCRIPTIONS_LIST = Endpoint("getSubscriptionsList", GET_SUBSCRIPTIONS_LIST_CHECKSUM_FIELDS, read_only=True)
GET_SUBSCRIPTION_PLANS = Endpoint("getSubscriptionPlans", GET_SUBSCRIPTION_PLANS_CHECKSUM_FIELDS, read_only=True)


class SubscriptionService(Service[ResultT]):
    """Subscription/rebilling operations."""

    # ---- Plan management ----

    def create_plan(self, **kwargs: Any) -> ResultT:
        """Create a new rebilling plan (``/createPlan``).

        Required kwargs:
            name, recurringAmount, currency,
            endAfter (object with day/month/year)
        Optional:
            initialAmount, startAfter, planStatus
        """
        return self._send(CREATE_PLAN, kwargs)

    def edit_plan(self, **kwargs: Any) -> ResultT:
        """Edit an existing rebilling plan (``/editPlan``).

        Required kwargs:
            planId
        Optional:
            name, initialAmount, recurringAmount, currency,
            endAfter, startAfter, planStatus
        """
        return self._send(EDIT_PLAN, kwargs)

    def get_plans_list(self, **kwargs: Any) -> ResultT:
        """Retrieve a list of rebilling plans (``/getPlansList``).

        Optional kwargs:
            planIds, currency, planStatus
        """
        return self._send(GET_PLANS_LIST, kwargs)

    # ---- Subscription management ----

    def create_subscription(self, **kwargs: Any) -> ResultT:
        """Create a new recurring subscription (``/createSubscription``).

        Required kwargs:
            userTokenId, planId, userPaymentOptionId, endAfter
        Optional:
            initialAmount, recurringAmount, currency,
            startAfter, dynamicDescriptor, deviceDetails,
            userDetails, billingAddress, urlDetails
        """
        return self._send(CREATE_SUBSCRIPTION, kwargs)

    def edit_subscription(self, **kwargs: Any) -> ResultT:
        """Edit an existing subscription (``/editSubscription``).

        Required kwargs:
            subscriptionId
        Optional:
            userPaymentOptionId, recurringAmount, currency,
            endAfter, startAfter
        """
        return self._send(EDIT_SUBSCRIPTION, kwargs)

    def cancel_subscription(self, **kwargs: Any) -> ResultT:
        """Cancel an existing subscription (``/cancelSubscription``).

        Required kwargs:
            subscriptionId
        """
        return self._send(CANCEL_SUBSCRIPTION, kwargs)

    def get_subscriptions_list(self, **kwargs: Any) -> ResultT:
        """Retrieve a list of subscriptions (``/getSubscriptionsList``).

        Optional kwargs:
            userTokenId, planIds, subscriptionIds, subscriptionStatuses (all but the first are lists)
        """
        if "subscriptionStatus" in kwargs:
            # Nuvei ignores this name, so the caller would get subscriptions of every status.
            raise ValidationError("Use subscriptionStatuses, a list, instead of subscriptionStatus")
        return self._send(GET_SUBSCRIPTIONS_LIST, kwargs)

    def get_subscription_plans(self, **kwargs: Any) -> ResultT:
        """Deprecated: Nuvei no longer serves ``/getSubscriptionPlans``. Use :meth:`get_plans_list`."""
        warnings.warn(
            "Nuvei no longer serves getSubscriptionPlans; use get_plans_list. This method will be removed in 2.0.0",
            DeprecationWarning,
            stacklevel=2,
        )
        return self._send(GET_SUBSCRIPTION_PLANS, kwargs)


AsyncSubscriptionService = SubscriptionService
