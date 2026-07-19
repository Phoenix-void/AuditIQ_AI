"""Auth-related email templates for welcome and password reset flows.

Provides plain-text and HTML render functions for transactional emails.
Templates use simple string formatting; no external templating engine required.
"""
from __future__ import annotations

from typing import Any

APP_NAME = "AuditIQ"
BASE_URL = "https://app.auditiq.com"


def render_welcome_email(name: str | None, email: str) -> dict[str, str]:
    """Render a welcome email for a newly registered user."""
    display_name = name or email.split("@")[0]
    subject = f"Welcome to {APP_NAME}, {display_name}!"
    text = (
        f"Hi {display_name},\n\n"
        f"Welcome to {APP_NAME}! Your account ({email}) has been created successfully.\n\n"
        f"Get started by exploring your dashboard:\n{BASE_URL}/dashboard\n\n"
        f"Best regards,\nThe {APP_NAME} Team"
    )
    html = (
        f"<div style='font-family: Arial, sans-serif; max-width: 480px; margin: 0 auto;'>"
        f"<h2>Welcome to {APP_NAME}, {display_name}!</h2>"
        f"<p>Your account (<strong>{email}</strong>) has been created successfully.</p>"
        f"<p><a href='{BASE_URL}/dashboard' style='background:#4f46e5;color:#fff;padding:10px 16px;"
        f"border-radius:6px;text-decoration:none;'>Go to Dashboard</a></p>"
        f"<p>Best regards,<br>The {APP_NAME} Team</p>"
        f"</div>"
    )
    return {"subject": subject, "text": text, "html": html}


def render_password_reset_email(email: str, reset_link: str) -> dict[str, str]:
    """Render a password reset email with a single-use reset link."""
    subject = f"Reset your {APP_NAME} password"
    text = (
        f"Hi there,\n\n"
        f"We received a request to reset the password for your {APP_NAME} account ({email}).\n\n"
        f"Click the link below to choose a new password. This link expires in 30 minutes.\n"
        f"{reset_link}\n\n"
        f"If you did not request this, you can safely ignore this email.\n\n"
        f"The {APP_NAME} Team"
    )
    html = (
        f"<div style='font-family: Arial, sans-serif; max-width: 480px; margin: 0 auto;'>"
        f"<h2>Reset your {APP_NAME} password</h2>"
        f"<p>We received a request to reset the password for <strong>{email}</strong>.</p>"
        f"<p><a href='{reset_link}' style='background:#4f46e5;color:#fff;padding:10px 16px;"
        f"border-radius:6px;text-decoration:none;'>Reset Password</a></p>"
        f"<p>This link expires in 30 minutes. If you did not request this, ignore this email.</p>"
        f"<p>The {APP_NAME} Team</p>"
        f"</div>"
    )
    return {"subject": subject, "text": text, "html": html}


def render_verification_email(email: str, verification_link: str) -> dict[str, str]:
    """Render an email verification message with a confirmation link."""
    subject = f"Verify your {APP_NAME} email address"
    text = (
        f"Hi there,\n\n"
        f"Please verify your email address ({email}) to activate your {APP_NAME} account.\n\n"
        f"Click here: {verification_link}\n\n"
        f"The {APP_NAME} Team"
    )
    html = (
        f"<div style='font-family: Arial, sans-serif; max-width: 480px; margin: 0 auto;'>"
        f"<h2>Verify your {APP_NAME} email</h2>"
        f"<p>Confirm <strong>{email}</strong> to activate your account.</p>"
        f"<p><a href='{verification_link}' style='background:#4f46e5;color:#fff;padding:10px 16px;"
        f"border-radius:6px;text-decoration:none;'>Verify Email</a></p>"
        f"<p>The {APP_NAME} Team</p>"
        f"</div>"
    )
    return {"subject": subject, "text": text, "html": html}


def render_audit_ready_email(email: str, report_link: str) -> dict[str, str]:
    """Render an audit-ready notification email."""
    subject = f"Your {APP_NAME} audit is ready"
    text = (
        f"Hi there,\n\n"
        f"Your AI readiness report has been generated and is ready to view.\n\n"
        f"View your report: {report_link}\n\n"
        f"The {APP_NAME} Team"
    )
    html = (
        f"<div style='font-family: Arial, sans-serif; max-width: 480px; margin: 0 auto;'>"
        f"<h2>Your {APP_NAME} audit is ready</h2>"
        f"<p>Your AI readiness report has been generated.</p>"
        f"<p><a href='{report_link}' style='background:#4f46e5;color:#fff;padding:10px 16px;"
        f"border-radius:6px;text-decoration:none;'>View Report</a></p>"
        f"<p>The {APP_NAME} Team</p>"
        f"</div>"
    )
    return {"subject": subject, "text": text, "html": html}


def render_billing_confirmation_email(email: str, plan: str) -> dict[str, str]:
    """Render a billing confirmation email after a successful upgrade."""
    subject = f"Your {APP_NAME} {plan.title()} plan is active"
    text = (
        f"Hi there,\n\n"
        f"Thank you for upgrading to the {plan.title()} plan. Your new entitlements are now active.\n\n"
        f"Manage your plan: {BASE_URL}/billing\n\n"
        f"The {APP_NAME} Team"
    )
    html = (
        f"<div style='font-family: Arial, sans-serif; max-width: 480px; margin: 0 auto;'>"
        f"<h2>Your {plan.title()} plan is active</h2>"
        f"<p>Thank you for upgrading. Your new entitlements are now active.</p>"
        f"<p><a href='{BASE_URL}/billing' style='background:#4f46e5;color:#fff;padding:10px 16px;"
        f"border-radius:6px;text-decoration:none;'>Manage Plan</a></p>"
        f"<p>The {APP_NAME} Team</p>"
        f"</div>"
    )
    return {"subject": subject, "text": text, "html": html}


def render_subscription_expiring_email(email: str, plan: str, days_left: int) -> dict[str, str]:
    """Render a subscription-expiring warning email."""
    subject = f"Your {APP_NAME} {plan.title()} plan expires soon"
    text = (
        f"Hi there,\n\n"
        f"Your {plan.title()} plan will renew in {days_left} day(s). "
        f"No action is needed unless you wish to cancel.\n\n"
        f"Manage your plan: {BASE_URL}/billing\n\n"
        f"The {APP_NAME} Team"
    )
    html = (
        f"<div style='font-family: Arial, sans-serif; max-width: 480px; margin: 0 auto;'>"
        f"<h2>Your {plan.title()} plan expires soon</h2>"
        f"<p>Your plan renews in {days_left} day(s).</p>"
        f"<p><a href='{BASE_URL}/billing' style='background:#4f46e5;color:#fff;padding:10px 16px;"
        f"border-radius:6px;text-decoration:none;'>Manage Plan</a></p>"
        f"<p>The {APP_NAME} Team</p>"
        f"</div>"
    )
    return {"subject": subject, "text": text, "html": html}
