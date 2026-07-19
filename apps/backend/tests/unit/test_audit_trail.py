"""Tests for audit trail logging."""
from __future__ import annotations

from unittest.mock import MagicMock, patch

from app.audit_trail import AuditAction, log_audit_event, log_data_access
from app.db.base import SessionLocal, init_db
from app.models.data_access_log import DataAccessLog
from app.models.user import User


def test_log_audit_event_persists_to_db() -> None:
    init_db()
    session = SessionLocal()
    try:
        user = User(email="audit-test@example.com", hashed_password="hash")
        session.add(user)
        session.commit()
        session.refresh(user)

        log_audit_event(
            action=AuditAction.USER_REGISTERED,
            user_id=user.id,
            resource="users",
            ip_address="127.0.0.1",
            user_agent="test-agent",
            metadata={"source": "test"},
        )

        logs = session.query(DataAccessLog).filter_by(user_id=user.id).all()
        assert len(logs) == 1
        assert logs[0].action_type == "user_registered"
        assert logs[0].resource_accessed == "users"
        assert logs[0].ip_address == "127.0.0.1"
    finally:
        session.close()


def test_log_data_access_wrapper() -> None:
    init_db()
    session = SessionLocal()
    try:
        user = User(email="audit-data@example.com", hashed_password="hash")
        session.add(user)
        session.commit()
        session.refresh(user)

        log_data_access(
            user_id=user.id,
            resource="businesses/123",
            ip_address="10.0.0.1",
        )

        logs = session.query(DataAccessLog).filter_by(user_id=user.id).all()
        assert len(logs) == 1
        assert logs[0].action_type == "data_accessed"
        assert logs[0].resource_accessed == "businesses/123"
    finally:
        session.close()


def test_log_audit_event_handles_db_failure() -> None:
    """Audit logging must not raise even if DB persistence fails."""
    with patch("app.audit_trail.SessionLocal") as mock_session_factory:
        mock_session = MagicMock()
        mock_session.commit.side_effect = Exception("db down")
        mock_session_factory.return_value.__enter__.return_value = mock_session
        # Should not raise
        log_audit_event(action=AuditAction.USER_LOGIN, user_id="u1")
