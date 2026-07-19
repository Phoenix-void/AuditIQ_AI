import time

from app.auth.security import (
    ACCESS_TOKEN_EXPIRE_MINUTES,
    REFRESH_TOKEN_EXPIRE_DAYS,
    create_access_token,
    create_refresh_token,
    decode_token,
    generate_csrf_token,
)


def test_access_token_is_short_lived() -> None:
    token = create_access_token("user-123")
    decoded = decode_token(token)
    assert decoded["sub"] == "user-123"
    assert decoded["type"] == "access"
    # Token should expire in ~15 minutes
    exp = decoded["exp"]
    now = time.time()
    assert 0 < (exp - now) <= (ACCESS_TOKEN_EXPIRE_MINUTES * 60) + 5


def test_refresh_token_is_long_lived() -> None:
    token = create_refresh_token("user-123")
    decoded = decode_token(token)
    assert decoded["sub"] == "user-123"
    assert decoded["type"] == "refresh"
    # Token should expire in ~30 days
    exp = decoded["exp"]
    now = time.time()
    assert 0 < (exp - now) <= (REFRESH_TOKEN_EXPIRE_DAYS * 24 * 60 * 60) + 5


def test_csrf_token_generation() -> None:
    token1 = generate_csrf_token()
    token2 = generate_csrf_token()
    assert len(token1) == 64  # 32 bytes hex = 64 chars
    assert token1 != token2  # Should be unique
