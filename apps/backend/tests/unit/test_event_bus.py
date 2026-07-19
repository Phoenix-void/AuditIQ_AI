"""Tests for event bus emission and queue routing."""
from __future__ import annotations

from unittest.mock import MagicMock, patch

import app.event_bus as event_bus
from app.queue import QUEUE_AUDIT, QUEUE_AI_COMPLETED, QUEUE_NOTIFICATIONS, QUEUE_WEBHOOKS


def _fake_redis() -> MagicMock:
    client = MagicMock()
    client.rpush.return_value = 1
    return client


def test_emit_user_registered_routes_to_notifications() -> None:
    with patch("app.event_bus.get_redis_client", return_value=_fake_redis()) as mock_get:
        event_bus.emit_user_registered("u1", "a@b.com")
        # Should push one job to notifications queue
        mock_redis = mock_get.return_value
        assert mock_redis.rpush.called
        queue, payload = mock_redis.rpush.call_args[0]
        assert queue == QUEUE_NOTIFICATIONS
        assert "welcome_email" in payload


def test_emit_audit_created_routes_to_audit_queue() -> None:
    with patch("app.event_bus.get_redis_client", return_value=_fake_redis()) as mock_get:
        event_bus.emit_audit_created("a1", "b1", "u1")
        mock_redis = mock_get.return_value
        queue, payload = mock_redis.rpush.call_args[0]
        assert queue == QUEUE_AUDIT
        assert "a1" in payload


def test_emit_audit_completed_routes_to_three_queues() -> None:
    with patch("app.event_bus.get_redis_client", return_value=_fake_redis()) as mock_get:
        event_bus.emit_audit_completed("a1", "b1", "u1", report_id="r1")
        mock_redis = mock_get.return_value
        # Three queues: ai:completed, notifications, webhooks
        queues = {call.args[0] for call in mock_redis.rpush.call_args_list}
        assert QUEUE_AI_COMPLETED in queues
        assert QUEUE_NOTIFICATIONS in queues
        assert QUEUE_WEBHOOKS in queues
        assert len(mock_redis.rpush.call_args_list) == 3


def test_emit_report_downloaded_routes_to_notifications() -> None:
    with patch("app.event_bus.get_redis_client", return_value=_fake_redis()) as mock_get:
        event_bus.emit_report_downloaded("r1", "a1", "u1")
        mock_redis = mock_get.return_value
        queue, _ = mock_redis.rpush.call_args[0]
        assert queue == QUEUE_NOTIFICATIONS


def test_emit_subscription_activated_routes_to_notifications() -> None:
    with patch("app.event_bus.get_redis_client", return_value=_fake_redis()) as mock_get:
        event_bus.emit_subscription_activated("s1", "u1", "pro")
        mock_redis = mock_get.return_value
        queue, _ = mock_redis.rpush.call_args[0]
        assert queue == QUEUE_NOTIFICATIONS


def test_emit_chat_started_routes_to_chat_queue() -> None:
    with patch("app.event_bus.get_redis_client", return_value=_fake_redis()) as mock_get:
        event_bus.emit_chat_started("u1", "sess1")
        mock_redis = mock_get.return_value
        queue, _ = mock_redis.rpush.call_args[0]
        assert "chat" in queue


def test_event_bus_fails_open_on_redis_error() -> None:
    import redis

    with patch("app.event_bus.get_redis_client", side_effect=redis.RedisError("down")):
        # Should not raise
        event_bus.emit_user_registered("u1", "a@b.com")
