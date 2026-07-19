"""Onboarding and product funnel analytics event tracking.

Emits structured analytics events (to logs and Redis) for funnel analysis:
registration start/finish, onboarding step completion, first audit, etc.
"""
from __future__ import annotations

import json
import time
from enum import Enum
from typing import Any, Optional

import redis

from app.config import settings
from app.logging import ai_logger, AI

ANALYTICS_PREFIX = "analytics:funnel"


class FunnelEvent(str, Enum):
    REGISTRATION_STARTED = "registration_started"
    REGISTRATION_COMPLETED = "registration_completed"
    ONBOARDING_STARTED = "onboarding_started"
    ONBOARDING_STEP_COMPLETED = "onboarding_step_completed"
    ONBOARDING_COMPLETED = "onboarding_completed"
    FIRST_AUDIT_STARTED = "first_audit_started"
    FIRST_AUDIT_COMPLETED = "first_audit_completed"


def get_redis_client() -> redis.Redis:
    return redis.Redis.from_url(settings.redis_url, decode_responses=True)


def track_event(
    event: FunnelEvent,
    user_id: Optional[str] = None,
    step: Optional[str] = None,
    metadata: Optional[dict[str, Any]] = None,
) -> None:
    """Record a funnel analytics event to logs and Redis counters."""
    payload = {
        "event": event.value,
        "user_id": user_id,
        "step": step,
        "timestamp": time.time(),
        "metadata": metadata or {},
    }
    ai_logger.log(AI, "funnel_event", extra={"funnel": json.dumps(payload, default=str)})

    try:
        client = get_redis_client()
        # Increment per-event counter
        client.incr(f"{ANALYTICS_PREFIX}:{event.value}:count")
        # Track unique users per event (set)
        if user_id:
            client.sadd(f"{ANALYTICS_PREFIX}:{event.value}:users", user_id)
            client.expire(f"{ANALYTICS_PREFIX}:{event.value}:users", 86400 * 30)
    except redis.RedisError:
        pass


def get_funnel_stats() -> dict[str, Any]:
    """Return aggregate funnel counts for all tracked events."""
    try:
        client = get_redis_client()
        stats: dict[str, Any] = {}
        for event in FunnelEvent:
            count = client.get(f"{ANALYTICS_PREFIX}:{event.value}:count")
            users = client.scard(f"{ANALYTICS_PREFIX}:{event.value}:users")
            stats[event.value] = {"count": int(count or 0), "unique_users": users}
        return stats
    except redis.RedisError:
        return {}
