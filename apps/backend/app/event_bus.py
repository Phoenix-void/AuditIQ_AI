"""Event bus connecting application actions to async worker scheduling.

Emits domain events and dispatches corresponding jobs to Redis-backed queues
so that heavy processing (AI, notifications, webhooks) happens asynchronously.
"""
from __future__ import annotations

import json
from typing import Any

import redis

from app.config import settings
from app.events import (
    AuditCompleted,
    AuditCreated,
    AuditFailed,
    BaseEvent,
    ChatStarted,
    EventType,
    ReportDownloaded,
    SubscriptionActivated,
    UserRegistered,
)
from app.logging import audit_logger, AUDIT
from app.queue import (
    QUEUE_AI_COMPLETED,
    QUEUE_AI_PROCESSING,
    QUEUE_AUDIT,
    QUEUE_NOTIFICATIONS,
    QUEUE_WEBHOOKS,
    build_queue_name,
)


def get_redis_client() -> redis.Redis:
    return redis.Redis.from_url(settings.redis_url, decode_responses=True)


def _publish(event: BaseEvent) -> None:
    """Persist the event to the audit log and enqueue downstream jobs."""
    # Structured audit log of the emitted event
    audit_logger.log(AUDIT, "event_emitted", extra={"event": event.to_dict()})

    try:
        client = get_redis_client()
        routing = _route_event(event)
        for queue, job_payload in routing:
            client.rpush(queue, json.dumps(job_payload))
    except redis.RedisError:
        # Fail open: deliver notifications synchronously when the queue is down
        _deliver_locally(event)


def _route_event(event: BaseEvent) -> list[tuple[str, dict[str, Any]]]:
    """Map an event to one or more (queue, job_payload) tuples."""
    p = event.payload
    if event.event_type == EventType.USER_REGISTERED:
        return [(QUEUE_NOTIFICATIONS, {"type": "welcome_email", "user_id": p.get("user_id")})]
    if event.event_type == EventType.AUDIT_CREATED:
        return [(QUEUE_AUDIT, {"audit_id": p.get("audit_id"), "user_id": p.get("user_id")})]
    if event.event_type == EventType.AUDIT_COMPLETED:
        return [
            (QUEUE_AI_COMPLETED, {"audit_id": p.get("audit_id"), "report_id": p.get("report_id")}),
            (QUEUE_NOTIFICATIONS, {"type": "audit_ready", "user_id": p.get("user_id")}),
            (QUEUE_WEBHOOKS, {"event": "audit.completed", "audit_id": p.get("audit_id")}),
        ]
    if event.event_type == EventType.AUDIT_FAILED:
        return [
            (QUEUE_NOTIFICATIONS, {"type": "audit_failed", "user_id": p.get("user_id")}),
            (QUEUE_WEBHOOKS, {"event": "audit.failed", "audit_id": p.get("audit_id")}),
        ]
    if event.event_type == EventType.REPORT_DOWNLOADED:
        return [(QUEUE_NOTIFICATIONS, {"type": "report_download", "user_id": p.get("user_id")})]
    if event.event_type == EventType.SUBSCRIPTION_ACTIVATED:
        return [(QUEUE_NOTIFICATIONS, {"type": "subscription_welcome", "user_id": p.get("user_id")})]
    if event.event_type == EventType.CHAT_STARTED:
        return [(build_queue_name("ai:chat"), {"session_id": p.get("session_id"), "user_id": p.get("user_id")})]
    return []


def _deliver_locally(event: BaseEvent) -> None:
    """Best-effort synchronous delivery when the queue is unavailable.

    Only notification jobs are delivered locally; AI/audit/webhook jobs are
    skipped because they require the async worker.
    """
    from app.db.base import SessionLocal
    from app.models.user import User
    from app.workers.tasks import send_notification_job

    for queue, job_payload in _route_event(event):
        if queue != QUEUE_NOTIFICATIONS:
            continue
        # Resolve email for the user when available
        user_id = job_payload.get("user_id")
        email = ""
        if user_id:
            try:
                with SessionLocal() as session:
                    user = session.get(User, user_id)
                    if user is not None:
                        email = user.email
            except Exception:  # noqa: BLE001 - best effort
                email = ""
        send_notification_job(job_payload.get("type", ""), {**job_payload, "email": email})


# Public emit helpers -------------------------------------------------------


def emit_user_registered(user_id: str, email: str) -> None:
    _publish(UserRegistered(user_id=user_id, email=email))


def emit_audit_created(audit_id: str, business_id: str, user_id: str) -> None:
    _publish(AuditCreated(audit_id=audit_id, business_id=business_id, user_id=user_id))


def emit_audit_completed(audit_id: str, business_id: str, user_id: str, report_id: str | None = None) -> None:
    _publish(AuditCompleted(audit_id=audit_id, business_id=business_id, user_id=user_id, report_id=report_id))


def emit_audit_failed(audit_id: str, business_id: str, user_id: str) -> None:
    _publish(AuditFailed(audit_id=audit_id, business_id=business_id, user_id=user_id))


def emit_report_downloaded(report_id: str, audit_id: str, user_id: str) -> None:
    _publish(ReportDownloaded(report_id=report_id, audit_id=audit_id, user_id=user_id))


def emit_subscription_activated(subscription_id: str, user_id: str, plan_tier: str) -> None:
    _publish(SubscriptionActivated(subscription_id=subscription_id, user_id=user_id, plan_tier=plan_tier))


def emit_chat_started(user_id: str, session_id: str) -> None:
    _publish(ChatStarted(user_id=user_id, session_id=session_id))
