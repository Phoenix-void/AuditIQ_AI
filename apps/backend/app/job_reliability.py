"""Idempotency and retry handling for background jobs and external callbacks.

Provides:
- An idempotency key store (Redis-backed) to deduplicate job execution.
- A retry decorator with exponential backoff for transient failures.
"""
from __future__ import annotations

import functools
import hashlib
import json
import time
from typing import Any, Callable, TypeVar

import redis

from app.config import settings
from app.logging import security_logger, SECURITY

T = TypeVar("T")


def get_redis_client() -> redis.Redis:
    return redis.Redis.from_url(settings.redis_url, decode_responses=True)


def generate_idempotency_key(*parts: Any) -> str:
    """Generate a stable idempotency key from job-identifying parts."""
    raw = "|".join(str(p) for p in parts)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def claim_idempotency_key(key: str, ttl_seconds: int = 86400) -> bool:
    """Atomically claim an idempotency key.

    Returns True if the key was claimed (first attempt), False if it already
    exists (duplicate). Uses SET NX with expiry for atomic deduplication.
    """
    try:
        client = get_redis_client()
        return bool(client.set(key, "1", nx=True, ex=ttl_seconds))
    except redis.RedisError:
        # Fail open: allow execution if Redis is unavailable
        return True


def check_idempotency(key: str) -> bool:
    """Return True if the key has already been claimed."""
    try:
        client = get_redis_client()
        return client.exists(key) > 0
    except redis.RedisError:
        return False


def retry(
    max_attempts: int = 3,
    backoff_base: float = 0.5,
    backoff_factor: float = 2.0,
    exceptions: tuple[type[BaseException], ...] = (Exception,),
) -> Callable[[Callable[..., T]], Callable[..., T]]:
    """Decorator that retries a function with exponential backoff.

    Args:
        max_attempts: Total number of attempts before giving up.
        backoff_base: Initial delay in seconds.
        backoff_factor: Multiplier applied to delay after each failure.
        exceptions: Tuple of exception types that trigger a retry.
    """

    def decorator(func: Callable[..., T]) -> Callable[..., T]:
        @functools.wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> T:
            last_exc: BaseException | None = None
            for attempt in range(1, max_attempts + 1):
                try:
                    return func(*args, **kwargs)
                except exceptions as exc:  # noqa: PERF203
                    last_exc = exc
                    if attempt == max_attempts:
                        break
                    delay = backoff_base * (backoff_factor ** (attempt - 1))
                    security_logger.log(
                        SECURITY,
                        "job_retry",
                        extra={"attempt": attempt, "error": str(exc), "delay": delay},
                    )
                    time.sleep(delay)
            assert last_exc is not None
            raise last_exc

        return wrapper

    return decorator


def with_idempotency(key_parts: tuple[Any, ...], ttl_seconds: int = 86400):
    """Decorator that guards a function with an idempotency key.

    If the key was already claimed, the wrapped function is skipped and
    returns None (already processed). Otherwise it runs normally.
    """

    def decorator(func: Callable[..., T]) -> Callable[..., T]:
        @functools.wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> T | None:
            key = generate_idempotency_key(*key_parts)
            if not claim_idempotency_key(key, ttl_seconds=ttl_seconds):
                security_logger.log(SECURITY, "idempotency_skip", extra={"key": key})
                return None
            return func(*args, **kwargs)

        return wrapper

    return decorator
