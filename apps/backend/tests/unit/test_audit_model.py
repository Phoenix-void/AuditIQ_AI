from datetime import datetime

from app.db.base import SessionLocal, init_db
from app.models.audit import Audit
from app.models.business import Business
from app.models.user import User


def test_audit_model_fields() -> None:
    init_db()
    session = SessionLocal()
    try:
        user = User(email="audit-owner@example.com", hashed_password="hash")
        session.add(user)
        session.commit()
        session.refresh(user)

        business = Business(user_id=user.id, name="Audit Business")
        session.add(business)
        session.commit()
        session.refresh(business)

        audit = Audit(
            business_id=business.id,
            user_id=user.id,
            status="submitted",
        )
        session.add(audit)
        session.commit()
        session.refresh(audit)

        # Verify all ERD fields are present
        assert audit.id is not None
        assert audit.business_id == business.id
        assert audit.user_id == user.id
        assert audit.status == "submitted"
        assert isinstance(audit.created_at, datetime)
        assert isinstance(audit.updated_at, datetime)
    finally:
        session.close()


def test_audit_defaults() -> None:
    init_db()
    session = SessionLocal()
    try:
        user = User(email="audit-default@example.com", hashed_password="hash")
        session.add(user)
        session.commit()
        session.refresh(user)

        business = Business(user_id=user.id, name="Default Audit Business")
        session.add(business)
        session.commit()
        session.refresh(business)

        audit = Audit(business_id=business.id, user_id=user.id)
        session.add(audit)
        session.commit()
        session.refresh(audit)

        # Verify defaults
        assert audit.status == "draft"
    finally:
        session.close()


def test_audit_cascade_delete() -> None:
    init_db()
    session = SessionLocal()
    try:
        user = User(email="audit-cascade@example.com", hashed_password="hash")
        session.add(user)
        session.commit()
        session.refresh(user)

        business = Business(user_id=user.id, name="Cascade Audit Business")
        session.add(business)
        session.commit()
        session.refresh(business)

        audit = Audit(business_id=business.id, user_id=user.id)
        session.add(audit)
        session.commit()
        session.refresh(audit)
        audit_id = audit.id

        # Delete user should cascade delete audit
        session.delete(user)
        session.commit()

        deleted = session.get(Audit, audit_id)
        assert deleted is None
    finally:
        session.close()
