"""Tests for domain event definitions."""
from __future__ import annotations

from app.events import (
    AuditCompleted,
    AuditCreated,
    ChatStarted,
    EventType,
    ReportDownloaded,
    SubscriptionActivated,
    UserRegistered,
)


def test_user_registered_event() -> None:
    event = UserRegistered(user_id="u1", email="a@b.com")
    assert event.event_type == EventType.USER_REGISTERED
    assert event.payload["user_id"] == "u1"
    assert event.payload["email"] == "a@b.com"
    assert "event_id" in event.to_dict()
    assert "occurred_at" in event.to_dict()


def test_audit_created_event() -> None:
    event = AuditCreated(audit_id="a1", business_id="b1", user_id="u1")
    assert event.event_type == EventType.AUDIT_CREATED
    assert event.payload["audit_id"] == "a1"
    assert event.payload["business_id"] == "b1"


def test_audit_completed_event() -> None:
    event = AuditCompleted(audit_id="a1", business_id="b1", user_id="u1", report_id="r1")
    assert event.event_type == EventType.AUDIT_COMPLETED
    assert event.payload["report_id"] == "r1"


def test_report_downloaded_event() -> None:
    event = ReportDownloaded(report_id="r1", audit_id="a1", user_id="u1")
    assert event.event_type == EventType.REPORT_DOWNLOADED
    assert event.payload["report_id"] == "r1"


def test_subscription_activated_event() -> None:
    event = SubscriptionActivated(subscription_id="s1", user_id="u1", plan_tier="pro")
    assert event.event_type == EventType.SUBSCRIPTION_ACTIVATED
    assert event.payload["plan_tier"] == "pro"


def test_chat_started_event() -> None:
    event = ChatStarted(user_id="u1", session_id="sess1")
    assert event.event_type == EventType.CHAT_STARTED
    assert event.payload["session_id"] == "sess1"


def test_event_to_dict_serializable() -> None:
    event = UserRegistered(user_id="u1", email="a@b.com")
    d = event.to_dict()
    assert d["event_type"] == "UserRegistered"
    assert isinstance(d["payload"], dict)
