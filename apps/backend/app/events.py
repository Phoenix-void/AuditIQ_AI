"""Domain event definitions for AuditIQ.

Events are plain dataclasses used to decouple application actions from
downstream processing (analytics, notifications, worker scheduling).
They are emitted via the event bus and consumed by async workers.
"""
from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Optional


class EventType(str, Enum):
    USER_REGISTERED = "UserRegistered"
    AUDIT_CREATED = "AuditCreated"
    AUDIT_COMPLETED = "AuditCompleted"
    AUDIT_FAILED = "AuditFailed"
    REPORT_DOWNLOADED = "ReportDownloaded"
    SUBSCRIPTION_ACTIVATED = "SubscriptionActivated"
    CHAT_STARTED = "ChatStarted"


@dataclass
class BaseEvent:
    """Base class for all domain events."""

    event_type: EventType = EventType.USER_REGISTERED
    event_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    occurred_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    payload: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "event_type": self.event_type.value,
            "event_id": self.event_id,
            "occurred_at": self.occurred_at.isoformat(),
            "payload": self.payload,
        }


@dataclass
class UserRegistered(BaseEvent):
    user_id: str = ""
    email: str = ""

    def __post_init__(self) -> None:
        self.event_type = EventType.USER_REGISTERED
        self.payload = {"user_id": self.user_id, "email": self.email}


@dataclass
class AuditCreated(BaseEvent):
    audit_id: str = ""
    business_id: str = ""
    user_id: str = ""

    def __post_init__(self) -> None:
        self.event_type = EventType.AUDIT_CREATED
        self.payload = {
            "audit_id": self.audit_id,
            "business_id": self.business_id,
            "user_id": self.user_id,
        }


@dataclass
class AuditCompleted(BaseEvent):
    audit_id: str = ""
    business_id: str = ""
    user_id: str = ""
    report_id: Optional[str] = None

    def __post_init__(self) -> None:
        self.event_type = EventType.AUDIT_COMPLETED
        self.payload = {
            "audit_id": self.audit_id,
            "business_id": self.business_id,
            "user_id": self.user_id,
            "report_id": self.report_id,
        }


@dataclass
class AuditFailed(BaseEvent):
    audit_id: str = ""
    business_id: str = ""
    user_id: str = ""

    def __post_init__(self) -> None:
        self.event_type = EventType.AUDIT_FAILED
        self.payload = {
            "audit_id": self.audit_id,
            "business_id": self.business_id,
            "user_id": self.user_id,
        }


@dataclass
class ReportDownloaded(BaseEvent):
    report_id: str = ""
    audit_id: str = ""
    user_id: str = ""

    def __post_init__(self) -> None:
        self.event_type = EventType.REPORT_DOWNLOADED
        self.payload = {
            "report_id": self.report_id,
            "audit_id": self.audit_id,
            "user_id": self.user_id,
        }


@dataclass
class SubscriptionActivated(BaseEvent):
    subscription_id: str = ""
    user_id: str = ""
    plan_tier: str = ""

    def __post_init__(self) -> None:
        self.event_type = EventType.SUBSCRIPTION_ACTIVATED
        self.payload = {
            "subscription_id": self.subscription_id,
            "user_id": self.user_id,
            "plan_tier": self.plan_tier,
        }


@dataclass
class ChatStarted(BaseEvent):
    user_id: str = ""
    session_id: str = ""

    def __post_init__(self) -> None:
        self.event_type = EventType.CHAT_STARTED
        self.payload = {"user_id": self.user_id, "session_id": self.session_id}


# Registry of event types for deserialization
EVENT_REGISTRY: dict[EventType, type[BaseEvent]] = {
    EventType.USER_REGISTERED: UserRegistered,
    EventType.AUDIT_CREATED: AuditCreated,
    EventType.AUDIT_COMPLETED: AuditCompleted,
    EventType.REPORT_DOWNLOADED: ReportDownloaded,
    EventType.SUBSCRIPTION_ACTIVATED: SubscriptionActivated,
    EventType.CHAT_STARTED: ChatStarted,
}
