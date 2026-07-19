from fastapi.testclient import TestClient

from app.db.base import init_db
from app.main import app


def test_auth_register_and_login() -> None:
    init_db()
    client = TestClient(app)
    payload = {"email": "auth@example.com", "password": "Password123!", "full_name": "Auth User"}

    register_response = client.post("/api/v1/auth/register", json=payload)
    assert register_response.status_code == 201
    data = register_response.json()
    assert "access_token" in data
    assert data["user_id"] is not None

    login_response = client.post("/api/v1/auth/login", json=payload)
    assert login_response.status_code == 200
    assert "access_token" in login_response.json()


def test_auth_register_duplicate_protection() -> None:
    init_db()
    client = TestClient(app)
    payload = {"email": "dup@example.com", "password": "Password123!"}

    first = client.post("/api/v1/auth/register", json=payload)
    assert first.status_code == 201

    second = client.post("/api/v1/auth/register", json=payload)
    assert second.status_code == 409
    assert "already exists" in second.json()["detail"].lower()


def test_auth_register_short_password_rejected() -> None:
    init_db()
    client = TestClient(app)
    payload = {"email": "short@example.com", "password": "123"}
    response = client.post("/api/v1/auth/register", json=payload)
    assert response.status_code == 422


def test_auth_login_invalid_credentials() -> None:
    init_db()
    client = TestClient(app)
    payload = {"email": "nope@example.com", "password": "wrongpass123"}
    response = client.post("/api/v1/auth/login", json=payload)
    assert response.status_code == 401


def test_auth_refresh_flow() -> None:
    init_db()
    client = TestClient(app)
    payload = {"email": "refresh@example.com", "password": "Password123!"}
    reg = client.post("/api/v1/auth/register", json=payload)
    assert reg.status_code == 201
    refresh_token = reg.json()["refresh_token"]
    assert refresh_token is not None

    refresh_resp = client.post("/api/v1/auth/refresh", json={"refresh_token": refresh_token})
    assert refresh_resp.status_code == 200
    assert "access_token" in refresh_resp.json()


def test_auth_refresh_invalid_token() -> None:
    init_db()
    client = TestClient(app)
    response = client.post("/api/v1/auth/refresh", json={"refresh_token": "garbage"})
    assert response.status_code == 401


def test_forgot_and_reset_password_flow() -> None:
    from unittest.mock import MagicMock, patch

    # Mock Redis so single-use token enforcement works in tests
    fake_redis = MagicMock()
    fake_redis.exists.return_value = 1  # token exists (unused)
    fake_redis.delete.return_value = 1

    with patch("app.password_reset.get_redis_client", return_value=fake_redis):
        init_db()
        client = TestClient(app)
        email = "resetflow@example.com"
        reg = client.post("/api/v1/auth/register", json={"email": email, "password": "Password123!"})
        assert reg.status_code == 201

        forgot = client.post("/api/v1/auth/forgot-password", json={"email": email})
        assert forgot.status_code == 202
        reset_token = forgot.json().get("reset_token")
        assert reset_token is not None

        new_pw = "NewPassword456!"
        reset = client.post("/api/v1/auth/reset-password", json={"token": reset_token, "new_password": new_pw})
        assert reset.status_code == 200

        login = client.post("/api/v1/auth/login", json={"email": email, "password": new_pw})
        assert login.status_code == 200

        # After consume, exists returns 0 (used)
        fake_redis.exists.return_value = 0
        reset_again = client.post("/api/v1/auth/reset-password", json={"token": reset_token, "new_password": "Another789!"})
        assert reset_again.status_code == 400


def test_reset_password_invalid_token() -> None:
    init_db()
    client = TestClient(app)
    response = client.post("/api/v1/auth/reset-password", json={"token": "bad", "new_password": "NewPassword456!"})
    assert response.status_code == 400


def test_email_verification_flow() -> None:
    from unittest.mock import MagicMock, patch

    fake_redis = MagicMock()
    fake_redis.exists.return_value = 1
    fake_redis.delete.return_value = 1

    with patch("app.email_verification.get_redis_client", return_value=fake_redis):
        init_db()
        client = TestClient(app)
        email = "verify@example.com"
        reg = client.post("/api/v1/auth/register", json={"email": email, "password": "Password123!"})
        assert reg.status_code == 201

        send = client.post("/api/v1/auth/verify-email/send", json={"email": email})
        assert send.status_code == 202
        token = send.json().get("verification_token")
        assert token is not None

        confirm = client.post("/api/v1/auth/verify-email/confirm", json={"token": token})
        assert confirm.status_code == 200

        # Single-use: reuse should fail
        fake_redis.exists.return_value = 0
        confirm_again = client.post("/api/v1/auth/verify-email/confirm", json={"token": token})
        assert confirm_again.status_code == 400

