"""Integration tests for workspace collaboration endpoints."""
from __future__ import annotations

from fastapi.testclient import TestClient

from app.db.base import SessionLocal, init_db
from app.main import app
from app.models.user import User
from app.models.workspace import Workspace, WorkspaceMember


def _register_user(client: TestClient, email: str) -> dict[str, str]:
    client.post(
        "/api/v1/auth/register",
        json={"email": email, "password": "Password123!", "full_name": email.split("@")[0]},
    )
    login = client.post("/api/v1/auth/login", json={"email": email, "password": "Password123!"})
    token = login.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_create_and_list_workspace(client: TestClient) -> None:
    init_db()
    headers = _register_user(client, "owner@example.com")
    create = client.post("/api/v1/workspaces", json={"name": "Acme Ops"}, headers=headers)
    assert create.status_code == 201
    ws_id = create.json()["id"]

    listing = client.get("/api/v1/workspaces", headers=headers)
    assert listing.status_code == 200
    assert any(w["id"] == ws_id for w in listing.json())


def test_invite_member_and_list_members(client: TestClient) -> None:
    init_db()
    owner_headers = _register_user(client, "owner2@example.com")
    member_headers = _register_user(client, "member@example.com")

    create = client.post("/api/v1/workspaces", json={"name": "Team Workspace"}, headers=owner_headers)
    ws_id = create.json()["id"]

    invite = client.post(
        "/api/v1/workspaces/{}/invite".format(ws_id),
        json={"email": "member@example.com", "role": "member"},
        headers=owner_headers,
    )
    assert invite.status_code == 201
    assert invite.json()["role"] == "member"

    members = client.get("/api/v1/workspaces/{}/members".format(ws_id), headers=owner_headers)
    assert members.status_code == 200
    assert len(members.json()) == 2


def test_invite_requires_owner(client: TestClient) -> None:
    init_db()
    owner_headers = _register_user(client, "owner3@example.com")
    other_headers = _register_user(client, "other@example.com")

    create = client.post("/api/v1/workspaces", json={"name": "Private WS"}, headers=owner_headers)
    ws_id = create.json()["id"]

    invite = client.post(
        "/api/v1/workspaces/{}/invite".format(ws_id),
        json={"email": "other@example.com", "role": "member"},
        headers=other_headers,
    )
    assert invite.status_code == 403
