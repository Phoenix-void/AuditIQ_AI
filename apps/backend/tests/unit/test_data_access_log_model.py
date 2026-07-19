from datetime import datetime

from app.db.base import SessionLocal, init_db
from app.models.data_access_log import DataAccessLog
from app.models.user import User


def test_data_access_log_model_fields() -> None:
    init_db()
    session = SessionLocal()
    try:
        user = User(email="log-owner@example.com", hashed_password="hash")
        session.add(user)
        session.commit()
        session.refresh(user)

        log = DataAccessLog(
            user_id=user.id,
            action_type="read",
            resource_accessed="report:123",
            ip_address="192.168.1.1",
            user_agent="Mozilla/5.0",
        )
        session.add(log)
        session.commit()
        session.refresh(log)

        # Verify all ERD fields are present
        assert log.id is not None
        assert log.user_id == user.id
        assert log.action_type == "read"
        assert log.resource_accessed == "report:123"
        assert log.ip_address == "192.168.1.1"
        assert log.user_agent == "Mozilla/5.0"
        assert isinstance(log.created_at, datetime)
    finally:
        session.close()


def test_data_access_log_nullable_user() -> None:
    init_db()
    session = SessionLocal()
    try:
        # Log without user_id (e.g., anonymous access attempt)
        log = DataAccessLog(
            user_id=None,
            action_type="write",
            resource_accessed="file:456",
            ip_address="10.0.0.1",
            user_agent="curl/7.68.0",
        )
        session.add(log)
        session.commit()
        session.refresh(log)

        assert log.user_id is None
        assert log.action_type == "write"
    finally:
        session.close()
