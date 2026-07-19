"""Integration tests for audit file upload endpoint."""
from __future__ import annotations

from fastapi.testclient import TestClient

from app.db.base import SessionLocal
from app.main import app
from app.models.audit import Audit
from app.models.business import Business
from app.models.user import User
from app.auth.security import get_user_id_from_token


def _create_audit(client: TestClient, auth_headers: dict[str, str]) -> str:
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
    return create.json()["id"]


def test_upload_file_requires_auth(client: TestClient, auth_headers: dict[str, str]) -> None:
    audit_id = _create_audit(client, auth_headers)
    # No auth header
    response = client.post(
        f"/api/v1/audits/{audit_id}/files",
        files={"file": ("doc.pdf", b"%PDF-1.4 test", "application/pdf")},
    )
    assert response.status_code == 401


def test_upload_valid_file(client: TestClient, auth_headers: dict[str, str]) -> None:
    audit_id = _create_audit(client, auth_headers)
    response = client.post(
        f"/api/v1/audits/{audit_id}/files",
        files={"file": ("report.pdf", b"%PDF-1.4 sample content", "application/pdf")},
        headers=auth_headers,
    )
    assert response.status_code == 201
    assert response.json()["filename"] == "report.pdf"
    assert response.json()["status"] == "uploaded"


def test_upload_rejects_unsupported_type(client: TestClient, auth_headers: dict[str, str]) -> None:
    audit_id = _create_audit(client, auth_headers)
    response = client.post(
        f"/api/v1/audits/{audit_id}/files",
        files={"file": ("malware.exe", b"MZ executable", "application/x-msdownload")},
        headers=auth_headers,
    )
    assert response.status_code == 400


def test_upload_rejects_oversized_file(client: TestClient, auth_headers: dict[str, str]) -> None:
    audit_id = _create_audit(client, auth_headers)
    big = b"x" * (21 * 1024 * 1024)  # 21 MB > 20 MB limit
    response = client.post(
        f"/api/v1/audits/{audit_id}/files",
        files={"file": ("big.pdf", big, "application/pdf")},
        headers=auth_headers,
    )
    # 400 = our validation; 413 = server body-size limit (also a valid rejection)
    assert response.status_code in (400, 413)
