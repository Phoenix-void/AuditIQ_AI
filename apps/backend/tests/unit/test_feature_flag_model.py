from datetime import datetime

from app.db.base import SessionLocal, init_db
from app.models.feature_flag import FeatureFlag


def test_feature_flag_model_fields() -> None:
    init_db()
    session = SessionLocal()
    try:
        flag = FeatureFlag(
            flag_key="new_dashboard",
            is_enabled=True,
            description="Enable the new dashboard UI",
        )
        session.add(flag)
        session.commit()
        session.refresh(flag)

        # Verify all ERD fields are present
        assert flag.flag_key == "new_dashboard"
        assert flag.is_enabled is True
        assert flag.description == "Enable the new dashboard UI"
        assert isinstance(flag.updated_at, datetime)
    finally:
        session.close()


def test_feature_flag_defaults() -> None:
    init_db()
    session = SessionLocal()
    try:
        flag = FeatureFlag(flag_key="beta_feature")
        session.add(flag)
        session.commit()
        session.refresh(flag)

        # Verify defaults
        assert flag.is_enabled is False
        assert flag.description is None
    finally:
        session.close()
