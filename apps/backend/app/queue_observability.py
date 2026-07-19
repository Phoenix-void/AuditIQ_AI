"""Observability for queue failures, retries, and long-running task states.

Tracks queue depth, job failures, retry counts, and task duration using
Redis counters/hashes and structured logging at the AI/SECURITY levels.
"""
from __future__ import annotations

import time
from typing import Any

import redis

from app.config import settings
from app.logging import ai_logger, AI, security_logger, SECURITY

# Redis key prefixes for observability metrics
METRIC_PREFIX = "metrics:queue"
FAILURE_PREFIX = "failures:queue"
RETRY_PREFIX = "retries:queue"
TASK_STATE_PREFIX = "taskstate"


def get_redis_client() -> redis.Redis:
    return redis.Redis.from_url(settings.redis_url, decode_responses=True)


def record_queue_depth(queue: str, depth: int) -> None:
    """Record the current depth of a queue."""
    try:
        client = get_redis_client()
        client.set(f"{METRIC_PREFIX}:{queue}:depth", depth)
    except redis.RedisError:
        pass


def record_failure(queue: str, job_id: str, error: str) -> None:
    """Record a job failure with its error message."""
    ai_logger.log(AI, "queue_failure", extra={"queue": queue, "job_id": job_id, "error": error})
    try:
        client = get_redis_client()
        client.hincrby(f"{FAILURE_PREFIX}:{queue}", job_id, 1)
        client.incr(f"{FAILURE_PREFIX}:{queue}:total")
    except redis.RedisError:
        pass


def record_retry(queue: str, job_id: str) -> None:
    """Record a retry attempt for a job."""
    security_logger.log(SECURITY, "queue_retry", extra={"queue": queue, "job_id": job_id})
    try:
        client = get_redis_client()
        client.hincrby(f"{RETRY_PREFIX}:{queue}", job_id, 1)
    except redis.RedisError:
        pass


def get_failure_count(queue: str) -> int:
    """Return total failure count for a queue."""
    try:
        client = get_redis_client()
        val = client.get(f"{FAILURE_PREFIX}:{queue}:total")
        return int(val) if val else 0
    except redis.RedisError:
        return 0


def set_task_state(task_id: str, state: str, meta: dict[str, Any] | None = None) -> None:
    """Record the state of a long-running task (pending, running, done, failed)."""
    try:
        client = get_redis_client()
        payload = {"state": state, "updated_at": time.time()}
        if meta:
            payload.update(meta)
        client.hset(f"{TASK_STATE_PREFIX}:{task_id}", mapping=payload)
    except redis.RedisError:
        pass


def get_task_state(task_id: str) -> dict[str, Any]:
    """Return the recorded state of a long-running task."""
    try:
        client = get_redis_client()
        data = client.hgetall(f"{TASK_STATE_PREFIX}:{task_id}")
        return data
    except redis.RedisError:
        return {}


def observe_long_running(task_id: str, func, *args: Any, **kwargs: Any) -> Any:
    """Wrap a long-running callable with state tracking and failure recording."""
    queue = kwargs.pop("_queue", "default")
    set_task_state(task_id, "running")
    try:
        result = func(*args, **kwargs)
        set_task_state(task_id, "done", {"result": "success"})
        return result
    except Exception as exc:  # noqa: BLE001
        set_task_state(task_id, "failed", {"error": str(exc)})
        record_failure(queue, task_id, str(exc))
        raise
