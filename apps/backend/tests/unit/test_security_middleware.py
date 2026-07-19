from fastapi.testclient import TestClient

from app.main import app


def test_security_headers_present() -> None:
    client = TestClient(app)
    response = client.get("/")
    assert response.status_code == 200
    assert response.headers.get("X-Content-Type-Options") == "nosniff"
    assert response.headers.get("X-Frame-Options") == "DENY"
    assert "max-age=31536000" in response.headers.get("Strict-Transport-Security", "")
    assert response.headers.get("Content-Security-Policy") is not None
    assert response.headers.get("Referrer-Policy") == "strict-origin-when-cross-origin"


def test_cors_headers_present() -> None:
    client = TestClient(app)
    response = client.options(
        "/",
        headers={
            "Origin": "http://localhost:5173",
            "Access-Control-Request-Method": "GET",
        },
    )
    assert response.status_code in (200, 400)  # CORS preflight
    # CORS headers should be present on actual requests
    response = client.get("/", headers={"Origin": "http://localhost:5173"})
    assert response.headers.get("access-control-allow-origin") == "http://localhost:5173"


def test_request_size_limit() -> None:
    client = TestClient(app)
    # Create a large payload (>10MB)
    large_payload = "x" * (11 * 1024 * 1024)
    response = client.post(
        "/api/v1/auth/login",
        json={"email": "test@example.com", "password": large_payload},
        headers={"content-length": str(len(large_payload))},
    )
    assert response.status_code == 413
