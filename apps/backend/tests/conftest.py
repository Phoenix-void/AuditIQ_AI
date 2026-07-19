from __future__ import annotations

import os
import sys
from pathlib import Path

import pytest

# Add the backend directory to the Python path
BACKEND_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND_DIR))

from fastapi.testclient import TestClient  # noqa: E402

from app.db.base import SessionLocal, init_db  # noqa: E402
from app.main import app  # noqa: E402


@pytest.fixture
def client() -> TestClient:
    """Provide a test client for the FastAPI app."""
    return TestClient(app)


@pytest.fixture
def db_session():
    """Provide a database session for tests."""
    init_db()
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()


@pytest.fixture
def auth_headers(client: TestClient) -> dict[str, str]:
    """Provide authentication headers for a test user."""
    init_db()
    payload = {"email": "test@example.com", "password": "Password123!"}
    response = client.post("/api/v1/auth/register", json=payload)
    if response.status_code == 409:  # User already exists
        response = client.post("/api/v1/auth/login", json=payload)
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}
