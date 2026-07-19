"""Tests for Redis-backed rate limiting."""
from __future__ import annotations

from unittest.mock import MagicMock, patch

import pytest
from fastapi import HTTPException, Request

from app.rate_limit import PlanTier, RATE_LIMIT_CONFIG, check_rate_limit


class FakeRequest:
    """Minimal request stub for rate limit tests."""

    def __init__(self, client_id: str | None = None, host: str = "127.0.0.1") -> None:
        self.state = MagicMock()
        self.state.user_id = client_id
        self.client = MagicMock()
        self.client.host = host


def _make_redis(count: int, window: int = 60) -> MagicMock:
    """Build a fake Redis client returning `count` for zcard."""
    client = MagicMock()
    pipe = MagicMock()
    pipe.zremrangebyscore.return_value = None
    pipe.zadd.return_value = None
    pipe.expire.return_value = None
    pipe.zcard.return_value = count
    # pipeline().execute() returns list of results for the 4 queued commands
    pipe.execute.return_value = [None, None, None, count]
    client.pipeline.return_value = pipe
    return client


def test_free_tier_allows_within_limit() -> None:
    req = FakeRequest(client_id="user-1")
    with patch("app.rate_limit.get_redis_client", return_value=_make_redis(10)):
        # Free tier limit is 60; 10 should pass
        check_rate_limit(req, PlanTier.FREE)


def test_free_tier_blocks_over_limit() -> None:
    req = FakeRequest(client_id="user-2")
    with patch("app.rate_limit.get_redis_client", return_value=_make_redis(61)):
        with pytest.raises(HTTPException) as exc_info:
            check_rate_limit(req, PlanTier.FREE)
        assert exc_info.value.status_code == 429


def test_pro_tier_has_higher_limit() -> None:
    req = FakeRequest(client_id="user-3")
    # Pro tier allows 600; 100 should pass
    with patch("app.rate_limit.get_redis_client", return_value=_make_redis(100)):
        check_rate_limit(req, PlanTier.PRO)


def test_enterprise_tier_has_highest_limit() -> None:
    req = FakeRequest(client_id="user-4")
    # Enterprise allows 3000; 500 should pass
    with patch("app.rate_limit.get_redis_client", return_value=_make_redis(500)):
        check_rate_limit(req, PlanTier.ENTERPRISE)


def test_rate_limit_config_values() -> None:
    assert RATE_LIMIT_CONFIG[PlanTier.FREE][0] == 60
    assert RATE_LIMIT_CONFIG[PlanTier.PRO][0] == 600
    assert RATE_LIMIT_CONFIG[PlanTier.ENTERPRISE][0] == 3000


def test_redis_unavailable_fails_open() -> None:
    req = FakeRequest(client_id="user-5")
    import redis

    with patch("app.rate_limit.get_redis_client", side_effect=redis.RedisError("down")):
        # Should not raise even if Redis is down
        check_rate_limit(req, PlanTier.FREE)
