from app.queue import (
    QUEUE_AUDIT,
    QUEUE_AI_COMPLETED,
    QUEUE_AI_PROCESSING,
    QUEUE_NOTIFICATIONS,
    QUEUE_WEBHOOKS,
    build_queue_name,
    dispatch_job,
)


def test_queue_helpers_use_expected_prefix_and_job_payload() -> None:
    audit_id = "audit-123"
    result = dispatch_job("audit", audit_id, payload={"source": "upload"})

    assert result["audit_id"] == audit_id
    assert result["status"] == "queued"
    assert result["payload"]["source"] == "upload"
    assert build_queue_name("audit") == "auditiq:audit"


def test_queue_naming_conventions() -> None:
    assert QUEUE_AUDIT == "auditiq:audit"
    assert QUEUE_AI_PROCESSING == "auditiq:ai:processing"
    assert QUEUE_AI_COMPLETED == "auditiq:ai:completed"
    assert QUEUE_NOTIFICATIONS == "auditiq:notifications"
    assert QUEUE_WEBHOOKS == "auditiq:webhooks"


def test_build_queue_name_with_custom_prefix() -> None:
    import os
    original_prefix = os.environ.get("AUDITIQ_QUEUE_PREFIX")
    try:
        os.environ["AUDITIQ_QUEUE_PREFIX"] = "custom"
        # Re-import to get the new prefix
        import importlib
        import app.queue
        importlib.reload(app.queue)
        from app.queue import QUEUE_AUDIT as CUSTOM_QUEUE_AUDIT
        assert CUSTOM_QUEUE_AUDIT == "custom:audit"
    finally:
        if original_prefix is None:
            os.environ.pop("AUDITIQ_QUEUE_PREFIX", None)
        else:
            os.environ["AUDITIQ_QUEUE_PREFIX"] = original_prefix
        importlib.reload(app.queue)
