"""Billing service: plan tiers, entitlements, and Stripe integration.

Stripe calls are best-effort and degrade gracefully when API keys are not
configured (e.g. local development). Plan state is persisted via the
Subscription model.
"""
from __future__ import annotations

from enum import Enum
from typing import Optional

from sqlalchemy.orm import Session

from app.config import settings
from app.logging import ai_logger as app_logger
from app.models.subscription import Subscription
from app.models.user import User


class PlanTier(str, Enum):
    FREE = "free"
    PRO = "pro"
    ENTERPRISE = "enterprise"


# Feature entitlements per plan tier
PLAN_ENTITLEMENTS: dict[PlanTier, dict[str, object]] = {
    PlanTier.FREE: {
        "audit_quota": 3,
        "max_file_size_mb": 20,
        "priority_support": False,
        "team_members": 1,
        "export_formats": ["pdf"],
    },
    PlanTier.PRO: {
        "audit_quota": 25,
        "max_file_size_mb": 50,
        "priority_support": True,
        "team_members": 5,
        "export_formats": ["pdf", "csv"],
    },
    PlanTier.ENTERPRISE: {
        "audit_quota": 1000,
        "max_file_size_mb": 200,
        "priority_support": True,
        "team_members": 100,
        "export_formats": ["pdf", "csv", "json"],
    },
}

# Stripe price ids per plan tier (configured via env in production)
STRIPE_PRICE_IDS: dict[PlanTier, str] = {
    PlanTier.FREE: "",
    PlanTier.PRO: settings.stripe_price_pro or "",
    PlanTier.ENTERPRISE: settings.stripe_price_enterprise or "",
}


def get_active_subscription(session: Session, user_id: str) -> Optional[Subscription]:
    return (
        session.query(Subscription)
        .filter(Subscription.user_id == user_id)
        .order_by(Subscription.created_at.desc())
        .first()
    )


def get_plan_tier(session: Session, user_id: str) -> PlanTier:
    sub = get_active_subscription(session, user_id)
    if sub is None:
        return PlanTier.FREE
    try:
        return PlanTier(sub.plan_tier)
    except ValueError:
        return PlanTier.FREE


def get_entitlements(session: Session, user_id: str) -> dict[str, object]:
    tier = get_plan_tier(session, user_id)
    return dict(PLAN_ENTITLEMENTS[tier])


def create_checkout_session(user: User, plan: PlanTier, success_url: str, cancel_url: str) -> dict:
    """Create a Stripe checkout session for a plan upgrade.

    Returns a dict with a `url` key. When Stripe is not configured, returns a
    mock session so the frontend flow can be exercised locally.
    """
    price_id = STRIPE_PRICE_IDS.get(plan, "")
    if not settings.stripe_secret_key or not price_id:
        app_logger.warning("Stripe not configured; returning mock checkout for plan %s", plan.value)
        return {
            "id": f"mock_cs_{user.id}_{plan.value}",
            "url": success_url,
            "plan": plan.value,
            "mock": True,
        }

    try:
        import stripe  # type: ignore

        stripe.api_key = settings.stripe_secret_key
        session = stripe.checkout.Session.create(
            mode="subscription",
            customer_email=user.email,
            line_items=[{"price": price_id, "quantity": 1}],
            success_url=success_url,
            cancel_url=cancel_url,
            metadata={"user_id": user.id, "plan": plan.value},
        )
        return {"id": session.id, "url": session.url, "plan": plan.value}
    except Exception as exc:  # noqa: BLE001 - best effort
        app_logger.error("Stripe checkout failed: %s", exc)
        return {"id": "", "url": cancel_url, "plan": plan.value, "error": str(exc)}


def apply_subscription_from_webhook(
    session: Session, user_id: str, plan: str, stripe_subscription_id: str, status: str = "active"
) -> Subscription:
    """Persist or update a subscription from a Stripe webhook event."""
    sub = (
        session.query(Subscription)
        .filter(Subscription.stripe_subscription_id == stripe_subscription_id)
        .first()
    )
    if sub is None:
        sub = Subscription(user_id=user_id, stripe_subscription_id=stripe_subscription_id)
        session.add(sub)
    sub.plan_tier = plan
    sub.status = status
    session.commit()
    session.refresh(sub)
    return sub


def check_expiring_subscriptions(session: Session, warn_days: int = 3) -> list[Subscription]:
    """Return active subscriptions expiring within `warn_days` days and notify."""
    from datetime import datetime, timedelta, timezone

    from app.services.notification_service import handle_subscription_expiring

    threshold = datetime.now(timezone.utc) + timedelta(days=warn_days)
    expiring = (
        session.query(Subscription)
        .filter(Subscription.status == "active")
        .filter(Subscription.current_period_end.isnot(None))
        .filter(Subscription.current_period_end <= threshold)
        .all()
    )
    for sub in expiring:
        user = session.get(User, sub.user_id)
        if user is not None:
            end = sub.current_period_end
            if end.tzinfo is None:
                end = end.replace(tzinfo=timezone.utc)
            days_left = max(0, (end - datetime.now(timezone.utc)).days)
            handle_subscription_expiring(sub.user_id, user.email, sub.plan_tier, days_left)
    return expiring
