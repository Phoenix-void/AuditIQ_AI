"""Unit tests for notification templates and subscription-expiring logic."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone

from app.email_templates import (
    render_audit_ready_email,
    render_billing_confirmation_email,
    render_subscription_expiring_email,
)
from app.models.subscription import Subscription
from app.models.user import User
from app.services.billing_service import check_expiring_subscriptions
from app.services import notification_service


def test_email_templates_render() -> None:
    ready = render_audit_ready_email("a@b.com", "http://x/report/1")
    assert "audit is ready" in ready["subject"].lower()
    billing = render_billing_confirmation_email("a@b.com", "pro")
    assert "pro" in billing["subject"].lower()
    expiring = render_subscription_expiring_email("a@b.com", "pro", 3)
    assert "3" in expiring["text"]


def test_check_expiring_subscriptions_notifies() -> None:
    from app.db.base import SessionLocal, init_db

    init_db()
    session = SessionLocal()
    try:
        user = User(email="expire@example.com", hashed_password="x")
        session.add(user)
        session.flush()
        sub = Subscription(
            user_id=user.id,
            plan_tier="pro",
            status="active",
            current_period_end=datetime.now(timezone.utc) + timedelta(days=2),
        )
        session.add(sub)
        session.commit()

        expiring = check_expiring_subscriptions(session, warn_days=3)
        assert len(expiring) == 1
        notes = notification_service.get_in_app_notifications(user.id)
        assert any("expiring" in n["title"].lower() for n in notes)
    finally:
        session.close()
