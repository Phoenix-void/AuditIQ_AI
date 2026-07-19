from datetime import datetime

from app.db.base import SessionLocal, init_db
from app.models.user import User


def test_user_model_fields() -> None:
    init_db()
    session = SessionLocal()
    try:
        user = User(
            email="test@example.com",
            hashed_password="hashed_password_here",
            full_name="Test User",
            role="user",
            is_active=True,
        )
        session.add(user)
        session.commit()
        session.refresh(user)

        # Verify all ERD fields are present
        assert user.id is not None
        assert user.email == "test@example.com"
        assert user.hashed_password == "hashed_password_here"
        assert user.full_name == "Test User"
        assert user.role == "user"
        assert user.is_active is True
        assert isinstance(user.created_at, datetime)
        assert isinstance(user.updated_at, datetime)
    finally:
        session.close()


def test_user_defaults() -> None:
    init_db()
    session = SessionLocal()
    try:
        user = User(email="default@example.com", hashed_password="hash")
        session.add(user)
        session.commit()
        session.refresh(user)

        # Verify defaults
        assert user.role == "user"
        assert user.is_active is True
        assert user.full_name is None
    finally:
        session.close()
