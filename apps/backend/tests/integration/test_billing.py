"""Integration tests for billing endpoints and plan-based state."""
from __future__ import annotations

from fastapi.testclient import TestClient

from app.db.base import SessionLocal
from app.main import app
from app.models.subscription import Subscription
from app.models.user import User


def test_list_plans_public(client: TestClient) -> None:
    response = client.get("/api/v1/billing/plans")
    assert response.status_code == 200
    tiers = {p["tier"] for p in response.json()["plans"]}
    assert {"free", "pro", "enterprise"} <= tiers


def test_subscription_defaults_to_free(client: TestClient, auth_headers: dict[str, str]) -> None:
    response = client.get("/api/v1/billing/subscription", headers=auth_headers)
    assert response.status_code == 200
    body = response.json()
    assert body["plan_tier"] == "free"
    assert body["entitlements"]["audit_quota"] == 3


def test_checkout_returns_url(client: TestClient, auth_headers: dict[str, str]) -> None:
    response = client.post(
        "/api/v1/billing/checkout",
        json={"plan": "pro", "success_url": "http://localhost/success", "cancel_url": "http://localhost/cancel"},
        headers=auth_headers,
    )
    assert response.status_code == 200
    assert "url" in response.json()


def test_webhook_activates_subscription(client: TestClient, auth_headers: dict[str, str]) -> None:
    # Get the user id from the auth token
    import jwt
    from app.auth.security import SECRET_KEY

    token = auth_headers["Authorization"].split(" ")[1]
    payload = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
    user_id = payload["sub"]

    event = {
        "type": "checkout.session.completed",
        "data": {
            "object": {
                "id": "sub_test_123",
                "metadata": {"user_id": user_id, "plan": "pro"},
            }
        },
    }
    response = client.post("/api/v1/billing/webhook", json=event)
    assert response.status_code == 200

    with SessionLocal() as session:
        sub = session.query(Subscription).filter(Subscription.stripe_subscription_id == "sub_test_123").first()
        assert sub is not None
        assert sub.plan_tier == "pro"

    # Subscription now reflects pro tier
    sub_response = client.get("/api/v1/billing/subscription", headers=auth_headers)
    assert sub_response.json()["plan_tier"] == "pro"
