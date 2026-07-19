from fastapi.testclient import TestClient

from app.main import app


def test_dashboard_summary_requires_auth() -> None:
    client = TestClient(app)

    response = client.get("/api/v1/dashboard/summary")

    assert response.status_code == 401


def test_dashboard_summary_endpoint(client: TestClient, auth_headers: dict[str, str]) -> None:
    response = client.get("/api/v1/dashboard/summary", headers=auth_headers)

    assert response.status_code == 200
    payload = response.json()
    assert payload["completed_audits"] >= 0
    assert payload["estimated_savings"] >= 0
    assert payload["plan_status"] in {"free", "pro", "enterprise"}
    assert "audit_quota" in payload
    assert "audits_used" in payload
    assert payload["audits_used"] <= payload["audit_quota"]


def test_dashboard_audits_requires_auth(client: TestClient) -> None:
    response = client.get("/api/v1/dashboard/audits")

    assert response.status_code == 401


def test_dashboard_audits_empty_state(client: TestClient, auth_headers: dict[str, str]) -> None:
    response = client.get("/api/v1/dashboard/audits", headers=auth_headers)

    assert response.status_code == 200
    payload = response.json()
    assert payload["items"] == []
    assert payload["total"] == 0
    assert payload["total_pages"] == 1
    assert payload["page"] == 1


def test_dashboard_audits_pagination_and_filter(
    client: TestClient, auth_headers: dict[str, str]
) -> None:
    # Create a couple of audits via the DB session through the auth_headers user.
    from app.db.base import SessionLocal
    from app.models.audit import Audit
    from app.models.business import Business
    from app.models.user import User
    from app.auth.security import get_user_id_from_token

    token = auth_headers["Authorization"].split(" ")[1]
    user_id = get_user_id_from_token(token)
    with SessionLocal() as session:
        user = session.get(User, user_id)
        business = Business(user_id=user_id, name="Test Co")
        session.add(business)
        session.commit()
        session.refresh(business)
        session.add(Audit(user_id=user_id, business_id=str(business.id), status="completed"))
        session.add(Audit(user_id=user_id, business_id=str(business.id), status="draft"))
        session.commit()

    # List all
    response = client.get("/api/v1/dashboard/audits", headers=auth_headers)
    assert response.status_code == 200
    assert response.json()["total"] == 2

    # Filter by status
    filtered = client.get(
        "/api/v1/dashboard/audits", headers=auth_headers, params={"status": "completed"}
    )
    assert filtered.status_code == 200
    assert filtered.json()["total"] == 1
    assert filtered.json()["items"][0]["status"] == "completed"

    # Pagination
    paged = client.get(
        "/api/v1/dashboard/audits", headers=auth_headers, params={"page": 1, "page_size": 1}
    )
    assert paged.status_code == 200
    assert paged.json()["total_pages"] == 2
    assert len(paged.json()["items"]) == 1
