from datetime import datetime

from app.db.base import SessionLocal, init_db
from app.models.user import User
from app.models.webhook import Webhook


def test_webhook_model_fields() -> None:
    init_db()
    session = SessionLocal()
    try:
        user = User(email="webhook-owner@example.com", hashed_password="hash")
        session.add(user)
        session.commit()
        session.refresh(user)

        webhook = Webhook(
            user_id=user.id,
            url="https://example.com/webhook",
            secret_token="secret_token_123",
            is_active=True,
        )
        session.add(webhook)
        session.commit()
        session.refresh(webhook)

        # Verify all ERD fields are present
        assert webhook.id is not None
        assert webhook.user_id == user.id
        assert webhook.url == "https://example.com/webhook"
        assert webhook.secret_token == "secret_token_123"
        assert webhook.is_active is True
        assert isinstance(webhook.created_at, datetime)
    finally:
        session.close()


def test_webhook_defaults() -> None:
    init_db()
    session = SessionLocal()
    try:
        user = User(email="webhook-default@example.com", hashed_password="hash")
        session.add(user)
        session.commit()
        session.refresh(user)

        webhook = Webhook(user_id=user.id, url="https://example.com/webhook2")
        session.add(webhook)
        session.commit()
        session.refresh(webhook)

        # Verify defaults
        assert webhook.is_active is True
        assert webhook.secret_token is None
    finally:
        session.close()


def test_webhook_cascade_delete() -> None:
    init_db()
    session = SessionLocal()
    try:
        user = User(email="webhook-cascade@example.com", hashed_password="hash")
        session.add(user)
        session.commit()
        session.refresh(user)

        webhook = Webhook(user_id=user.id, url="https://example.com/webhook3")
        session.add(webhook)
        session.commit()
        session.refresh(webhook)
        webhook_id = webhook.id

        # Delete user should cascade delete webhook
        session.delete(user)
        session.commit()

        deleted = session.get(Webhook, webhook_id)
        assert deleted is None
    finally:
        session.close()
