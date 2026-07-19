"""Billing endpoints: plan tiers, checkout, webhooks, and subscription state."""
from __future__ import annotations

import json
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.auth.security import get_user_id_from_token
from app.db.base import SessionLocal
from app.models.subscription import Subscription
from app.models.user import User
from app.services.billing_service import (
    PlanTier,
    STRIPE_PRICE_IDS,
    apply_subscription_from_webhook,
    create_checkout_session,
    get_active_subscription,
    get_entitlements,
    get_plan_tier,
)
from app.services.notification_service import handle_subscription_activated
from app.observability import track_posthog

router = APIRouter(prefix="/billing", tags=["billing"])
bearer_scheme = HTTPBearer(auto_error=False)


def get_db() -> Session:
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    session: Session = Depends(get_db),
) -> User:
    if credentials is None:
        raise HTTPException(status_code=401, detail="Not authenticated")
    user_id = get_user_id_from_token(credentials.credentials)
    if user_id is None:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    user = session.get(User, user_id)
    if user is None or not user.is_active:
        raise HTTPException(status_code=401, detail="User not found or inactive")
    return user


@router.get("/plans")
def list_plans() -> dict:
    """Return available plan tiers and their Stripe price ids."""
    return {
        "plans": [
            {"tier": tier.value, "price_id": STRIPE_PRICE_IDS[tier]}
            for tier in PlanTier
        ]
    }


@router.get("/subscription")
def get_subscription(user: User = Depends(get_current_user), session: Session = Depends(get_db)) -> dict:
    """Return the current user's subscription state and entitlements."""
    sub: Optional[Subscription] = get_active_subscription(session, user.id)
    tier = get_plan_tier(session, user.id)
    return {
        "plan_tier": tier.value,
        "status": sub.status if sub else "none",
        "current_period_end": sub.current_period_end.isoformat() if sub and sub.current_period_end else None,
        "entitlements": get_entitlements(session, user.id),
    }


@router.post("/checkout")
def create_checkout(
    payload: dict,
    user: User = Depends(get_current_user),
    session: Session = Depends(get_db),
) -> dict:
    """Create a Stripe checkout session for a plan upgrade."""
    plan_value = payload.get("plan", "pro")
    try:
        plan = PlanTier(plan_value)
    except ValueError:
        raise HTTPException(status_code=400, detail=f"Unknown plan tier: {plan_value}")

    success_url = payload.get("success_url", "http://localhost:5173/billing/success")
    cancel_url = payload.get("cancel_url", "http://localhost:5173/billing/cancel")
    return create_checkout_session(user, plan, success_url, cancel_url)


@router.post("/webhook")
async def stripe_webhook(request: Request, session: Session = Depends(get_db)) -> dict:
    """Handle Stripe webhook events for subscription lifecycle."""
    from app.config import settings
    from app.event_bus import emit_subscription_activated

    payload = await request.body()
    sig_header = request.headers.get("stripe-signature", "")

    if not settings.stripe_secret_key or not settings.stripe_webhook_secret:
        # Local/dev mode: accept a JSON body describing the event
        try:
            event = json.loads(payload or b"{}")
        except json.JSONDecodeError:
            raise HTTPException(status_code=400, detail="Invalid webhook payload")
    else:
        try:
            import stripe  # type: ignore

            stripe.api_key = settings.stripe_secret_key
            event = stripe.Webhook.construct_event(
                payload, sig_header, settings.stripe_webhook_secret
            )
        except Exception as exc:  # noqa: BLE001
            raise HTTPException(status_code=400, detail=f"Webhook error: {exc}")

    event_type = event.get("type") if isinstance(event, dict) else getattr(event, "type", "")
    data = event.get("data", {}) if isinstance(event, dict) else {}
    obj = data.get("object", {}) if isinstance(data, dict) else {}

    if event_type in ("checkout.session.completed", "customer.subscription.created", "customer.subscription.updated"):
        user_id = obj.get("metadata", {}).get("user_id") or (obj.get("metadata", {}) or {}).get("user_id")
        plan = obj.get("metadata", {}).get("plan") or (obj.get("metadata", {}) or {}).get("plan") or "pro"
        stripe_sub_id = obj.get("id", "")
        if user_id:
            apply_subscription_from_webhook(session, user_id, plan, stripe_sub_id, status="active")
            emit_subscription_activated(subscription_id=stripe_sub_id, user_id=user_id, plan_tier=plan)
            user = session.get(User, user_id)
            if user is not None:
                handle_subscription_activated(user_id, user.email, plan)
                track_posthog("subscription_activated", distinct_id=user_id, props={"plan": plan})

    return {"received": True}
