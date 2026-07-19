"""Tests for auth email templates."""
from __future__ import annotations

from app.email_templates import (
    render_password_reset_email,
    render_verification_email,
    render_welcome_email,
)


def test_welcome_email_contains_name_and_link() -> None:
    result = render_welcome_email("Alice", "alice@example.com")
    assert "Alice" in result["subject"]
    assert "alice@example.com" in result["text"]
    assert "dashboard" in result["html"]
    assert result["html"].startswith("<div")


def test_password_reset_email_contains_link() -> None:
    result = render_password_reset_email("bob@example.com", "https://app.auditiq.com/reset?token=abc")
    assert "Reset your" in result["subject"]
    assert "https://app.auditiq.com/reset?token=abc" in result["text"]
    assert "expires in 30 minutes" in result["text"]


def test_verification_email_contains_link() -> None:
    result = render_verification_email("carol@example.com", "https://app.auditiq.com/verify?token=xyz")
    assert "Verify your" in result["subject"]
    assert "xyz" in result["html"]


def test_welcome_email_falls_back_to_email_prefix() -> None:
    result = render_welcome_email(None, "dave@example.com")
    assert "dave" in result["subject"].lower()
