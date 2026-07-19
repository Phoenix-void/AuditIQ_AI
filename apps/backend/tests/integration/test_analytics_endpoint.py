"""Integration tests for the funnel analytics ingestion endpoint."""
from __future__ import annotations

from fastapi.testclient import TestClient

from app.main import app


def test_funnel_event_accepted() -> None:
    client = TestClient(app)

    response = client.post(
        "/api/v1/analytics/funnel",
        json={"event": "registration_started", "step": "email", "metadata": {"source": "home"}},
    )

    assert response.status_code == 202
    assert response.json()["status"] == "accepted"


def test_funnel_event_unknown_event_still_accepted() -> None:
    client = TestClient(app)

    response = client.post(
        "/api/v1/analytics/funnel",
        json={"event": "some_unknown_event"},
    )

    assert response.status_code == 202
    assert response.json()["status"] == "accepted"
