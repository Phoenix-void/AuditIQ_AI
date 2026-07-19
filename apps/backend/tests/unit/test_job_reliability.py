"""Tests for idempotency and retry handling."""
from __future__ import annotations

from unittest.mock import MagicMock, patch

import app.job_reliability as jr


def _fake_redis(existing: set[str] | None = None) -> MagicMock:
    client = MagicMock()
    store: dict[str, str] = {k: "1" for k in (existing or set())}

    def fake_set(key, value, nx=False, ex=None):
        if nx and key in store:
            return False
        store[key] = value
        return True

    def fake_exists(key):
        return 1 if key in store else 0

    client.set.side_effect = fake_set
    client.exists.side_effect = fake_exists
    return client


def test_generate_idempotency_key_is_stable() -> None:
    k1 = jr.generate_idempotency_key("audit", "a1", "u1")
    k2 = jr.generate_idempotency_key("audit", "a1", "u1")
    assert k1 == k2
    assert len(k1) == 64  # sha256 hex


def test_claim_idempotency_key_first_time() -> None:
    with patch("app.job_reliability.get_redis_client", return_value=_fake_redis()):
        assert jr.claim_idempotency_key("key1") is True
        # Second claim should fail (duplicate)
        assert jr.claim_idempotency_key("key1") is False


def test_check_idempotency() -> None:
    with patch("app.job_reliability.get_redis_client", return_value=_fake_redis({"keyX"})):
        assert jr.check_idempotency("keyX") is True
        assert jr.check_idempotency("keyY") is False


def test_retry_succeeds_on_second_attempt() -> None:
    calls = {"n": 0}

    @jr.retry(max_attempts=3, backoff_base=0.01)
    def flaky():
        calls["n"] += 1
        if calls["n"] < 2:
            raise ValueError("transient")
        return "ok"

    with patch("app.job_reliability.time.sleep"):
        result = flaky()
    assert result == "ok"
    assert calls["n"] == 2


def test_retry_exhausts_attempts() -> None:
    @jr.retry(max_attempts=2, backoff_base=0.01)
    def always_fails():
        raise RuntimeError("boom")

    with patch("app.job_reliability.time.sleep"):
        try:
            always_fails()
            assert False, "should have raised"
        except RuntimeError:
            pass


def test_with_idempotency_skips_duplicate() -> None:
    with patch("app.job_reliability.get_redis_client", return_value=_fake_redis()):
        calls = {"n": 0}

        @jr.with_idempotency(key_parts=("job", "a1"))
        def do_work():
            calls["n"] += 1
            return "done"

        assert do_work() == "done"
        assert do_work() is None  # second call skipped
        assert calls["n"] == 1
