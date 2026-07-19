from __future__ import annotations

import json
import os
from typing import Any

from app.workers.tasks import process_audit_job

QUEUE_PREFIX = os.getenv("AUDITIQ_QUEUE_PREFIX", "auditiq")

# Queue naming conventions
QUEUE_AUDIT = f"{QUEUE_PREFIX}:audit"
QUEUE_AI_PROCESSING = f"{QUEUE_PREFIX}:ai:processing"
QUEUE_AI_COMPLETED = f"{QUEUE_PREFIX}:ai:completed"
QUEUE_NOTIFICATIONS = f"{QUEUE_PREFIX}:notifications"
QUEUE_WEBHOOKS = f"{QUEUE_PREFIX}:webhooks"


def build_queue_name(kind: str) -> str:
    """Build a queue name from a kind identifier."""
    return f"{QUEUE_PREFIX}:{kind}"


def dispatch_job(kind: str, audit_id: str, payload: dict[str, Any] | None = None) -> dict[str, Any]:
    """Dispatch a job to the appropriate queue."""
    if kind != "audit":
        raise ValueError(f"Unsupported queue kind: {kind}")
    return process_audit_job(audit_id=audit_id, payload=payload)
