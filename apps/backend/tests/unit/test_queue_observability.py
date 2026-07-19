"""Tests for queue observability."""
from __future__ import annotations

from unittest.mock import MagicMock, patch

import app.queue_observability as obs


def _fake_redis() -> MagicMock:
    client = MagicMock()
    client.set.return_value = True
    client.get.return_value = None
    client.hincrby.return_value = 1
    client.incr.return_value = 1
    client.hset.return_value = True
    client.hgetall.return_value = {"state": "done", "result": "success"}
    return client


def test_record_queue_depth() -> None:
    with patch("app.queue_observability.get_redis_client", return_value=_fake_redis()) as mock_get:
        obs.record_queue_depth("audit", 5)
        mock_redis = mock_get.return_value
        mock_redis.set.assert_called_once()


def test_record_failure_logs_and_increments() -> None:
    with patch("app.queue_observability.get_redis_client", return_value=_fake_redis()) as mock_get:
        obs.record_failure("audit", "job1", "boom")
        mock_redis = mock_get.return_value
        mock_redis.hincrby.assert_called()
        mock_redis.incr.assert_called()


def test_record_retry() -> None:
    with patch("app.queue_observability.get_redis_client", return_value=_fake_redis()) as mock_get:
        obs.record_retry("audit", "job1")
        mock_redis = mock_get.return_value
        mock_redis.hincrby.assert_called()


def test_set_and_get_task_state() -> None:
    fake = _fake_redis()
    with patch("app.queue_observability.get_redis_client", return_value=fake) as mock_get:
        obs.set_task_state("task1", "running")
        state = obs.get_task_state("task1")
        assert state.get("state") == "done"  # mock returns done


def test_observe_long_running_success() -> None:
    fake = _fake_redis()
    with patch("app.queue_observability.get_redis_client", return_value=fake):
        calls = {"n": 0}

        def work():
            calls["n"] += 1
            return "result"

        result = obs.observe_long_running("task1", work)
        assert result == "result"
        assert calls["n"] == 1


def test_observe_long_running_failure_records() -> None:
    fake = _fake_redis()
    with patch("app.queue_observability.get_redis_client", return_value=fake):
        def boom():
            raise ValueError("fail")

        try:
            obs.observe_long_running("task1", boom, _queue="audit")
            assert False, "should raise"
        except ValueError:
            pass
        # Failure should be recorded
        fake.hincrby.assert_called()
        fake.incr.assert_called()
