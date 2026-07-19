"""Integration tests for in-app notifications and audit events."""
from __future__ import annotations

from unittest.mock import patch

from fastapi.testclient import TestClient

from app.db.base import SessionLocal
from app.main import app
from app.models.audit import Audit
from app.models.report import Report
from app.models.user import User
from app.services import notification_service


def test_notifications_require_auth(client: TestClient) -> None:
    response = client.get("/api/v1/notifications")
    assert response.status_code == 401


def test_audit_completed_emits_notification(
    client: TestClient, auth_headers: dict[str, str]
) -> None:
    create = client.post(
        "/api/v1/audits",
        json={
            "business_objective": "Reduce manual data entry.",
            "primary_bottleneck": "Manual reconciliation.",
            "status": "draft",
        },
        headers=auth_headers,
    )
    assert create.status_code == 201
    audit_id = create.json()["id"]

    fake_analysis = type(
        "A",
        (),
        {
            "executive_summary": "Automate.",
            "ai_readiness_score": 65,
            "automation_opportunities": ["RPA"],
            "estimated_savings_low": 20000,
            "estimated_savings_high": 50000,
            "roadmap_30_days": ["Map"],
            "roadmap_90_days": ["Pilot"],
            "roadmap_180_days": ["Scale"],
            "roadmap_360_days": ["Optimize"],
            "priority_matrix": [],
        },
    )()

    with patch("app.audit_lifecycle.generate_audit_analysis", return_value=fake_analysis):
        proc = client.post(f"/api/v1/audits/{audit_id}/process", headers=auth_headers)
        assert proc.status_code == 202

    with SessionLocal() as session:
        user = session.query(User).first()
        notes = notification_service.get_in_app_notifications(user.id)
        assert any(n["title"] == "Your audit is ready" for n in notes)

    response = client.get("/api/v1/notifications", headers=auth_headers)
    assert response.status_code == 200
    assert any(n["title"] == "Your audit is ready" for n in response.json()["notifications"])
