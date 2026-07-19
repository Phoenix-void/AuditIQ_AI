"""Integration tests for onboarding persistence."""
from fastapi.testclient import TestClient

from app.auth.security import create_access_token
from app.db.base import SessionLocal, init_db
from app.main import app
from app.models.business import Business
from app.models.user import User


def _make_client_and_token() -> tuple[TestClient, str, str]:
    init_db()
    client = TestClient(app)
    with SessionLocal() as session:
        user = User(email="onboard@example.com", hashed_password="x", full_name="Onboard User")
        session.add(user)
        session.commit()
        session.refresh(user)
        uid = str(user.id)
    token = create_access_token(uid)
    return client, token, uid


def test_complete_onboarding_creates_business() -> None:
    client, token, uid = _make_client_and_token()
    payload = {
        "industry": "retail",
        "business_type": "ecommerce",
        "employee_count": 25,
        "revenue_range": "1M-10M",
        "country": "US",
        "pain_points": ["manual invoicing", "poor data"],
    }
    response = client.post(
        f"/api/v1/onboarding?token={token}",
        json=payload,
    )
    assert response.status_code == 201
    data = response.json()
    assert data["user_id"] == uid
    assert data["business_id"]

    with SessionLocal() as session:
        biz = session.query(Business).filter(Business.user_id == uid).first()
        assert biz is not None
        assert biz.industry == "retail"
        assert biz.employee_count == 25
        assert "manual invoicing" in (biz.description or "")


def test_onboarding_requires_valid_token() -> None:
    init_db()
    client = TestClient(app)
    response = client.post("/api/v1/onboarding?token=bad", json={"industry": "retail"})
    assert response.status_code == 401


def test_onboarding_updates_existing_business() -> None:
    client, token, uid = _make_client_and_token()
    # First call
    client.post(f"/api/v1/onboarding?token={token}", json={"industry": "retail", "employee_count": 10})
    # Second call updates same business
    response = client.post(
        f"/api/v1/onboarding?token={token}",
        json={"industry": "healthcare", "employee_count": 50},
    )
    assert response.status_code == 201

    with SessionLocal() as session:
        biz = session.query(Business).filter(Business.user_id == uid).all()
        assert len(biz) == 1
        assert biz[0].industry == "healthcare"
        assert biz[0].employee_count == 50
