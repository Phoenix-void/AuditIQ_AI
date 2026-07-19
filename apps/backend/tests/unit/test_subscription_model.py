from datetime import datetime, timedelta, timezone

from app.db.base import SessionLocal, init_db
from app.models.subscription import Subscription
from app.models.user import User


def test_subscription_model_fields() -> None:
    init_db()
    session = SessionLocal()
    try:
        user = User(email="sub-owner@example.com", hashed_password="hash")
        session.add(user)
        session.commit()
        session.refresh(user)

        subscription = Subscription(
            user_id=user.id,
            stripe_subscription_id="sub_1234567890",
            status="active",
            plan_tier="pro",
            current_period_end=datetime.now(timezone.utc) + timedelta(days=30),
        )
        session.add(subscription)
        session.commit()
        session.refresh(subscription)

        # Verify all ERD fields are present
        assert subscription.id is not None
        assert subscription.user_id == user.id
        assert subscription.stripe_subscription_id == "sub_1234567890"
        assert subscription.status == "active"
        assert subscription.plan_tier == "pro"
        assert isinstance(subscription.current_period_end, datetime)
        assert isinstance(subscription.created_at, datetime)
    finally:
        session.close()


def test_subscription_defaults() -> None:
    init_db()
    session = SessionLocal()
    try:
        user = User(email="sub-default@example.com", hashed_password="hash")
        session.add(user)
        session.commit()
        session.refresh(user)

        subscription = Subscription(user_id=user.id)
        session.add(subscription)
        session.commit()
        session.refresh(subscription)

        # Verify defaults
        assert subscription.status == "active"
        assert subscription.plan_tier == "free"
        assert subscription.stripe_subscription_id is None
    finally:
        session.close()


def test_subscription_cascade_delete() -> None:
    init_db()
    session = SessionLocal()
    try:
        user = User(email="sub-cascade@example.com", hashed_password="hash")
        session.add(user)
        session.commit()
        session.refresh(user)

        subscription = Subscription(user_id=user.id, stripe_subscription_id="sub_cascade")
        session.add(subscription)
        session.commit()
        session.refresh(subscription)
        subscription_id = subscription.id

        # Delete user should cascade delete subscription
        session.delete(user)
        session.commit()

        deleted = session.get(Subscription, subscription_id)
        assert deleted is None
    finally:
        session.close()
