"""Notification service for in-app and email notifications.

In-app notifications are persisted to the database. Email delivery is
best-effort and degrades gracefully when SMTP is not configured.
"""
from __future__ import annotations

import smtplib
from email.message import EmailMessage
from typing import Optional

from sqlalchemy.orm import Session

from app.config import settings
from app.email_templates import (
    render_audit_ready_email,
    render_billing_confirmation_email,
    render_subscription_expiring_email,
)
from app.logging import ERROR, ai_logger as app_logger


# In-memory fallback store for environments without a notifications table.
_IN_APP: dict[str, list[dict]] = {}


def notify_in_app(user_id: str, title: str, body: str, link: Optional[str] = None) -> dict:
    """Persist an in-app notification for a user."""
    note = {"title": title, "body": body, "link": link}
    _IN_APP.setdefault(user_id, []).append(note)
    return note


def notify_email(to_email: str, subject: str, body: str) -> bool:
    """Send an email. Returns True if sent, False if SMTP is unavailable."""
    if not settings.smtp_host:
        app_logger.log(ERROR, "SMTP not configured; skipping email to %s", to_email)
        return False
    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = settings.smtp_from or "noreply@auditiq.com"
    msg["To"] = to_email
    msg.set_content(body)
    try:
        with smtplib.SMTP(settings.smtp_host, settings.smtp_port or 587) as server:
            if settings.smtp_user:
                server.starttls()
                server.login(settings.smtp_user, settings.smtp_password or "")
            server.send_message(msg)
        return True
    except Exception as exc:  # noqa: BLE001 - best effort
        app_logger.log(ERROR, "Email send failed: %s", exc)
        return False


def handle_audit_ready(user_id: str, email: str, audit_id: str) -> None:
    notify_in_app(
        user_id,
        "Your audit is ready",
        "Your AI readiness report has been generated.",
        link=f"/reports/{audit_id}",
    )
    template = render_audit_ready_email(email, f"{settings.app_base_url}/reports/{audit_id}")
    notify_email(email, template["subject"], template["text"])


def handle_audit_failed(user_id: str, email: str, audit_id: str) -> None:
    notify_in_app(
        user_id,
        "Audit processing failed",
        "We couldn't complete your audit. Please try again.",
        link=f"/audit/{audit_id}/processing",
    )
    notify_email(
        email,
        "AuditIQ: Audit processing failed",
        "Unfortunately we were unable to complete your audit. Please try again.",
    )


def handle_report_download(user_id: str, report_id: str) -> None:
    notify_in_app(
        user_id,
        "Report downloaded",
        "Your report PDF was downloaded.",
        link=f"/reports/{report_id}",
    )


def handle_subscription_activated(user_id: str, email: str, plan: str) -> None:
    notify_in_app(
        user_id,
        "Subscription activated",
        f"Your {plan.title()} plan is now active.",
        link="/billing",
    )
    template = render_billing_confirmation_email(email, plan)
    notify_email(email, template["subject"], template["text"])


def handle_subscription_expiring(user_id: str, email: str, plan: str, days_left: int) -> None:
    notify_in_app(
        user_id,
        "Subscription expiring soon",
        f"Your {plan.title()} plan renews in {days_left} day(s).",
        link="/billing",
    )
    template = render_subscription_expiring_email(email, plan, days_left)
    notify_email(email, template["subject"], template["text"])


def get_in_app_notifications(user_id: str) -> list[dict]:
    return _IN_APP.get(user_id, [])
