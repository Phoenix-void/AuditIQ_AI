"""Feature flag evaluation service for controlled releases.

Provides a simple abstraction over the `feature_flags` table, supporting
boolean flag lookups with safe defaults when a flag is not configured.
"""
from __future__ import annotations

from typing import Optional

from sqlalchemy.orm import Session

from app.db.base import SessionLocal
from app.models.feature_flag import FeatureFlag


class FeatureFlagService:
    """Evaluate feature flags from the database with caching-friendly reads."""

    @staticmethod
    def is_enabled(flag_key: str, default: bool = False) -> bool:
        """Return whether a feature flag is enabled.

        Falls back to `default` if the flag does not exist or the DB is unavailable.
        """
        try:
            session = SessionLocal()
            try:
                flag = session.get(FeatureFlag, flag_key)
                if flag is None:
                    return default
                return flag.is_enabled
            finally:
                session.close()
        except Exception:
            # Never block features on DB errors; use safe default
            return default

    @staticmethod
    def set_flag(flag_key: str, is_enabled: bool, description: Optional[str] = None) -> FeatureFlag:
        """Create or update a feature flag."""
        session = SessionLocal()
        try:
            flag = session.get(FeatureFlag, flag_key)
            if flag is None:
                flag = FeatureFlag(flag_key=flag_key)
                session.add(flag)
            flag.is_enabled = is_enabled
            if description is not None:
                flag.description = description
            session.commit()
            session.refresh(flag)
            return flag
        finally:
            session.close()

    @staticmethod
    def get_all_flags(session: Session) -> list[FeatureFlag]:
        """Return all feature flags (used by admin endpoints)."""
        return session.query(FeatureFlag).all()
