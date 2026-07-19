"""Audit trail logging for sensitive actions and data access events.

Provides structured logging of security-relevant events to both the application
logger (AUDIT level) and the `data_access_logs` table for persistence.
"""
from __future__ import annotations

import json
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Optional

from app.db.base import SessionLocal
from app.logging import AUDIT, audit_logger
from app.models.data_access_log import DataAccessLog


class AuditAction(str, Enum):
    USER_REGISTERED = "user_registered"
    USER_LOGIN = "user_login"
    USER_LOGOUT = "user_logout"
    PASSWORD_RESET_REQUESTED = "password_reset_requested"
    PASSWORD_RESET_COMPLETED = "password_reset_completed"
    BUSINESS_CREATED = "business_created"
    BUSINESS_UPDATED = "business_updated"
    BUSINESS_DELETED = "business_deleted"
    AUDIT_CREATED = "audit_created"
    AUDIT_COMPLETED = "audit_completed"
    REPORT_DOWNLOADED = "report_downloaded"
    SUBSCRIPTION_ACTIVATED = "subscription_activated"
    SUBSCRIPTION_CANCELLED = "subscription_cancelled"
    WEBHOOK_CREATED = "webhook_created"
    WEBHOOK_DELETED = "webhook_deleted"
    DATA_ACCESSED = "data_accessed"
    FEATURE_FLAG_TOGGLED = "feature_flag_toggled"


def _now() -> datetime:
    return datetime.now(timezone.utc)


def log_audit_event(
    action: AuditAction,
    user_id: Optional[str] = None,
    resource: str = "",
    ip_address: Optional[str] = None,
    user_agent: Optional[str] = None,
    metadata: Optional[dict[str, Any]] = None,
) -> None:
    """Log an audit event to the AUDIT logger and persist to data_access_logs.

    Sensitive actions are recorded with a consistent schema so they can be
    reviewed, exported, or used for compliance reporting.
    """
    event = {
        "action": action.value,
        "user_id": user_id,
        "resource": resource,
        "ip_address": ip_address,
        "user_agent": user_agent,
        "timestamp": _now().isoformat(),
        "metadata": metadata or {},
    }

    # Structured log line at AUDIT level
    audit_logger.log(
        AUDIT,
        "audit_event",
        extra={"audit_event": json.dumps(event, default=str)},
    )

    # Persist to database (best-effort; do not block request on failure)
    try:
        session = SessionLocal()
        try:
            log = DataAccessLog(
                user_id=user_id,
                action_type=action.value,
                resource_accessed=resource or action.value,
                ip_address=ip_address,
                user_agent=user_agent,
            )
            session.add(log)
            session.commit()
        finally:
            session.close()
    except Exception:
        # Audit logging must never break the main request flow
        audit_logger.exception("Failed to persist audit event to database")


def log_data_access(
    user_id: Optional[str],
    resource: str,
    ip_address: Optional[str] = None,
    user_agent: Optional[str] = None,
) -> None:
    """Convenience wrapper for logging generic data access events."""
    log_audit_event(
        action=AuditAction.DATA_ACCESSED,
        user_id=user_id,
        resource=resource,
        ip_address=ip_address,
        user_agent=user_agent,
    )
