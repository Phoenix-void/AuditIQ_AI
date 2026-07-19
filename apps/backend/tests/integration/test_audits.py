"""Integration tests for audit creation endpoints."""
from __future__ import annotations

from fastapi.testclient import TestClient

from app.main import app

VALID_PAYLOAD = {
    "business_objective": "Reduce manual data entry across finance operations.",
    "primary_bottleneck": "Invoice reconciliation is fully manual.",
    "industry": "retail",
    "tools_used": ["Excel", "QuickBooks"],
    "status": "draft",
}


def test_create_audit_requires_auth(client: TestClient) -> None:
    response = client.post("/api/v1/audits", json=VALID_PAYLOAD)
    assert response.status_code == 401


def test_create_audit_success(client: TestClient, auth_headers: dict[str, str]) -> None:
    response = client.post("/api/v1/audits", json=VALID_PAYLOAD, headers=auth_headers)

    assert response.status_code == 201
    payload = response.json()
    assert "id" in payload
    assert payload["status"] == "draft"
    assert "business_id" in payload


def test_create_audit_validation_error(client: TestClient, auth_headers: dict[str, str]) -> None:
    # business_objective too short
    bad = {"business_objective": "short", "primary_bottleneck": "x"}
    response = client.post("/api/v1/audits", json=bad, headers=auth_headers)

    assert response.status_code == 422


def test_create_audit_then_listed_in_dashboard(
    client: TestClient, auth_headers: dict[str, str]
) -> None:
    create = client.post("/api/v1/audits", json=VALID_PAYLOAD, headers=auth_headers)
    assert create.status_code == 201

    listing = client.get("/api/v1/dashboard/audits", headers=auth_headers)
    assert listing.status_code == 200
    assert listing.json()["total"] >= 1
