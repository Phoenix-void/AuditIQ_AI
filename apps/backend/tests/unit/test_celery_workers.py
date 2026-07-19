from app.workers.tasks import (
    dispatch_webhook_job,
    process_ai_completion_job,
    process_audit_job,
    send_notification_job,
)


def test_process_audit_job() -> None:
    result = process_audit_job("audit-123", payload={"source": "upload"})
    assert result["audit_id"] == "audit-123"
    assert result["status"] == "queued"
    assert result["payload"]["source"] == "upload"


def test_process_ai_completion_job() -> None:
    result = process_ai_completion_job("audit-456", payload={"model": "gpt-4o"})
    assert result["audit_id"] == "audit-456"
    assert result["status"] == "ai_completed"
    assert result["payload"]["model"] == "gpt-4o"


def test_send_notification_job() -> None:
    result = send_notification_job("audit_ready", payload={"user_id": "user-789", "audit_id": "audit-1"})
    assert result["notification_type"] == "audit_ready"
    assert result["status"] == "notification_sent"
    assert result["payload"]["user_id"] == "user-789"


def test_dispatch_webhook_job() -> None:
    result = dispatch_webhook_job("https://example.com/webhook", payload={"event": "subscription_activated"})
    assert result["webhook_url"] == "https://example.com/webhook"
    assert result["status"] == "webhook_queued"
    assert result["payload"]["event"] == "subscription_activated"
