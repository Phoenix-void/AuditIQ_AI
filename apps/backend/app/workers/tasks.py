from __future__ import annotations

from typing import Any

from app.services.notification_service import (
    handle_audit_failed,
    handle_audit_ready,
    handle_report_download,
)


def process_audit_job(audit_id: str, payload: dict[str, Any] | None = None) -> dict[str, Any]:
    """Process an audit job asynchronously.

    This is the core worker function that handles audit processing.
    In production, this would trigger the AI pipeline, OCR, and report generation.
    """
    return {
        "audit_id": audit_id,
        "status": "queued",
        "payload": payload or {},
        "message": "Audit processing job registered",
    }


def process_ai_completion_job(audit_id: str, payload: dict[str, Any] | None = None) -> dict[str, Any]:
    """Process AI completion job for an audit."""
    return {
        "audit_id": audit_id,
        "status": "ai_completed",
        "payload": payload or {},
        "message": "AI completion job registered",
    }


def send_notification_job(notification_type: str, payload: dict[str, Any] | None = None) -> dict[str, Any]:
    """Send a notification job (email, in-app, etc.)."""
    payload = payload or {}
    user_id = payload.get("user_id", "")
    email = payload.get("email", "")
    if notification_type == "audit_ready":
        handle_audit_ready(user_id, email, payload.get("audit_id", ""))
    elif notification_type == "audit_failed":
        handle_audit_failed(user_id, email, payload.get("audit_id", ""))
    elif notification_type == "report_download":
        handle_report_download(user_id, payload.get("report_id", ""))
    return {
        "notification_type": notification_type,
        "status": "notification_sent",
        "payload": payload,
        "message": "Notification delivered",
    }


def dispatch_webhook_job(webhook_url: str, payload: dict[str, Any] | None = None) -> dict[str, Any]:
    """Dispatch a webhook job to external systems."""
    return {
        "webhook_url": webhook_url,
        "status": "webhook_queued",
        "payload": payload or {},
        "message": "Webhook job registered",
    }
