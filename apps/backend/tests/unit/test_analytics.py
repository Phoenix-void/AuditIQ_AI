"""Tests for funnel analytics tracking."""
from __future__ import annotations

from unittest.mock import MagicMock, patch

import app.analytics as analytics
from app.analytics import FunnelEvent, get_funnel_stats, track_event


def _fake_redis() -> MagicMock:
    client = MagicMock()
    client.incr.return_value = 1
    client.sadd.return_value = 1
    client.scard.return_value = 1
    client.get.return_value = "5"
    client.expire.return_value = True
    return client


def test_track_event_logs_and_increments() -> None:
    with patch("app.analytics.get_redis_client", return_value=_fake_redis()) as mock_get:
        track_event(FunnelEvent.ONBOARDING_COMPLETED, user_id="u1")
        mock_redis = mock_get.return_value
        mock_redis.incr.assert_called()
        mock_redis.sadd.assert_called()


def test_track_event_without_user() -> None:
    with patch("app.analytics.get_redis_client", return_value=_fake_redis()) as mock_get:
        track_event(FunnelEvent.REGISTRATION_STARTED)
        mock_redis = mock_get.return_value
        # No user_id means sadd should not be called
        mock_redis.sadd.assert_not_called()


def test_get_funnel_stats() -> None:
    with patch("app.analytics.get_redis_client", return_value=_fake_redis()) as mock_get:
        stats = get_funnel_stats()
        assert FunnelEvent.ONBOARDING_COMPLETED.value in stats
        assert stats[FunnelEvent.ONBOARDING_COMPLETED.value]["count"] == 5
