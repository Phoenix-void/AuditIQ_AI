"""Redis-backed rate limiting with tiered thresholds.

Provides sliding-window rate limiting keyed by client identifier and plan tier.
Free, Pro, and Enterprise tiers have distinct request quotas per time window.
"""
from __future__ import annotations

import time
from enum import Enum
from typing import Optional

import redis
from fastapi import HTTPException, Request, status
from starlette.responses import JSONResponse

from app.config import settings


class PlanTier(str, Enum):
    FREE = "free"
    PRO = "pro"
    ENTERPRISE = "enterprise"


# Mapping of plan tier to (max_requests, window_seconds)
RATE_LIMIT_CONFIG: dict[PlanTier, tuple[int, int]] = {
    PlanTier.FREE: (settings.rate_limit_free_requests, settings.rate_limit_free_window_seconds),
    PlanTier.PRO: (settings.rate_limit_pro_requests, settings.rate_limit_pro_window_seconds),
    PlanTier.ENTERPRISE: (settings.rate_limit_enterprise_requests, settings.rate_limit_enterprise_window_seconds),
}


def get_redis_client() -> redis.Redis:
    """Create a Redis client from settings."""
    return redis.Redis.from_url(settings.redis_url, decode_responses=True)


def _get_client_key(request: Request, tier: PlanTier) -> str:
    """Build a unique rate-limit key for the client and tier."""
    # Prefer authenticated user id, fall back to IP
    client_id = getattr(request.state, "user_id", None)
    if not client_id:
        client_id = request.client.host if request.client else "anonymous"
    return f"ratelimit:{tier.value}:{client_id}"


def check_rate_limit(request: Request, tier: PlanTier = PlanTier.FREE) -> None:
    """Enforce rate limit for the given plan tier.

    Raises HTTPException 429 if the limit is exceeded.
    Falls back to allowing the request if Redis is unavailable.
    """
    max_requests, window = RATE_LIMIT_CONFIG[tier]
    key = _get_client_key(request, tier)

    try:
        client = get_redis_client()
        now = time.time()
        window_start = now - window

        # Sliding window using a sorted set of timestamps
        pipe = client.pipeline()
        pipe.zremrangebyscore(key, 0, window_start)
        pipe.zadd(key, {str(now): now})
        pipe.expire(key, window)
        pipe.zcard(key)
        _, _, _, count = pipe.execute()

        if count > max_requests:
            retry_after = int(window - (now - window_start))
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Rate limit exceeded. Please retry later.",
                headers={"Retry-After": str(max(1, retry_after))},
            )
    except redis.RedisError:
        # Fail open: allow request if Redis is unreachable
        pass


def rate_limit_middleware(tier: PlanTier = PlanTier.FREE):
    """Factory returning a middleware that applies rate limiting for a tier."""

    async def middleware(request: Request, call_next):
        # Skip rate limiting for health checks
        if request.url.path.endswith(("/health", "/ready", "/")):
            return await call_next(request)

        try:
            check_rate_limit(request, tier)
        except HTTPException as exc:
            return JSONResponse(
                status_code=exc.status_code,
                content={"detail": exc.detail},
                headers=exc.headers,
            )
        return await call_next(request)

    return middleware
