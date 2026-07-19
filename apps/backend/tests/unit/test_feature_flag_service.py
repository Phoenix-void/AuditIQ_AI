"""Tests for feature flag evaluation service."""
from __future__ import annotations

from app.db.base import SessionLocal, init_db
from app.models.feature_flag import FeatureFlag
from app.services.feature_flag_service import FeatureFlagService


def test_flag_default_when_missing() -> None:
    init_db()
    # A non-existent flag should return the safe default (False)
    assert FeatureFlagService.is_enabled("nonexistent_flag") is False
    assert FeatureFlagService.is_enabled("nonexistent_flag", default=True) is True


def test_set_and_read_flag() -> None:
    init_db()
    FeatureFlagService.set_flag("new_dashboard", True, "New dashboard UI")
    assert FeatureFlagService.is_enabled("new_dashboard") is True

    FeatureFlagService.set_flag("new_dashboard", False)
    assert FeatureFlagService.is_enabled("new_dashboard") is False


def test_flag_persisted_in_db() -> None:
    init_db()
    FeatureFlagService.set_flag("beta_feature", True, "Beta test")
    session = SessionLocal()
    try:
        flag = session.get(FeatureFlag, "beta_feature")
        assert flag is not None
        assert flag.is_enabled is True
        assert flag.description == "Beta test"
    finally:
        session.close()
