from datetime import datetime

from app.db.base import SessionLocal, init_db
from app.models.business import Business
from app.models.user import User


def test_business_model_fields() -> None:
    init_db()
    session = SessionLocal()
    try:
        user = User(email="owner@example.com", hashed_password="hash")
        session.add(user)
        session.commit()
        session.refresh(user)

        business = Business(
            user_id=user.id,
            name="Test Business",
            industry="Technology",
            business_type="SaaS",
            employee_count=50,
            revenue_range="$1M-$10M",
            country="USA",
            website_url="https://test.com",
            description="A test business",
        )
        session.add(business)
        session.commit()
        session.refresh(business)

        # Verify all ERD fields are present
        assert business.id is not None
        assert business.user_id == user.id
        assert business.name == "Test Business"
        assert business.industry == "Technology"
        assert business.business_type == "SaaS"
        assert business.employee_count == 50
        assert business.revenue_range == "$1M-$10M"
        assert business.country == "USA"
        assert business.website_url == "https://test.com"
        assert business.description == "A test business"
        assert isinstance(business.created_at, datetime)
    finally:
        session.close()


def test_business_cascade_delete() -> None:
    init_db()
    session = SessionLocal()
    try:
        user = User(email="cascade@example.com", hashed_password="hash")
        session.add(user)
        session.commit()
        session.refresh(user)

        business = Business(user_id=user.id, name="Cascade Business")
        session.add(business)
        session.commit()
        session.refresh(business)
        business_id = business.id

        # Delete user should cascade delete business
        session.delete(user)
        session.commit()

        deleted = session.get(Business, business_id)
        assert deleted is None
    finally:
        session.close()
