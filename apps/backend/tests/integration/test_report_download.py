"""Integration tests for report PDF download with event tracking."""
from __future__ import annotations

from unittest.mock import patch

from fastapi.testclient import TestClient

from app.db.base import SessionLocal
from app.main import app
from app.models.audit import Audit
from app.models.business import Business
from app.models.report import Report
from app.models.user import User


def _create_completed_audit_with_report(client: TestClient, auth_headers: dict[str, str]) -> str:
    create = client.post(
        "/api/v1/audits",
        json={
            "business_objective": "Reduce manual data entry across finance operations.",
            "primary_bottleneck": "Invoice reconciliation is fully manual.",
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
            "executive_summary": "Automate reconciliation to save time.",
            "ai_readiness_score": 70,
            "automation_opportunities": ["RPA for invoices"],
            "estimated_savings_low": 30000,
            "estimated_savings_high": 80000,
            "roadmap_30_days": ["Map process"],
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
        report = session.query(Report).filter(Report.audit_id == audit_id).first()
        assert report is not None
        return str(report.id)


def test_download_report_requires_auth(client: TestClient, auth_headers: dict[str, str]) -> None:
    report_id = _create_completed_audit_with_report(client, auth_headers)
    response = client.get(f"/api/v1/reports/{report_id}/download")
    assert response.status_code == 401


def test_download_report_returns_pdf_and_emits_event(
    client: TestClient, auth_headers: dict[str, str]
) -> None:
    report_id = _create_completed_audit_with_report(client, auth_headers)

    with patch("app.routers.reports.emit_report_downloaded") as mock_emit:
        response = client.get(f"/api/v1/reports/{report_id}/download", headers=auth_headers)

    assert response.status_code == 200
    assert response.headers["content-type"] == "application/pdf"
    assert "attachment" in response.headers["content-disposition"]
    assert response.content.startswith(b"%PDF")
    mock_emit.assert_called_once()
