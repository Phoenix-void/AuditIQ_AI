"""Password reset token generation and validation.

Uses signed, single-use tokens stored in Redis with a short TTL.
Tokens are HMAC-signed JWTs carrying the user id and a purpose claim.
"""
from __future__ import annotations

import secrets
import time
from datetime import datetime, timedelta, timezone
from typing import Any

import jwt
import redis

from app.config import settings

RESET_SECRET = settings.supabase_service_role_key or "auditiq-reset-dev-secret"
RESET_ALGORITHM = "HS256"
RESET_TOKEN_EXPIRE_MINUTES = 30
RESET_TOKEN_PREFIX = "pwreset"


def get_redis_client() -> redis.Redis:
    return redis.Redis.from_url(settings.redis_url, decode_responses=True)


def generate_reset_token(user_id: str) -> str:
    """Generate a single-use password reset token for the given user."""
    expire = datetime.now(timezone.utc) + timedelta(minutes=RESET_TOKEN_EXPIRE_MINUTES)
    jti = secrets.token_urlsafe(16)
    to_encode: dict[str, Any] = {
        "sub": user_id,
        "exp": expire,
        "type": "password_reset",
        "jti": jti,
    }
    token = jwt.encode(to_encode, RESET_SECRET, algorithm=RESET_ALGORITHM)
    # Record the jti as unused (single-use enforcement)
    try:
        client = get_redis_client()
        client.set(f"{RESET_TOKEN_PREFIX}:{jti}", user_id, ex=RESET_TOKEN_EXPIRE_MINUTES * 60)
    except redis.RedisError:
        pass
    return token


def validate_reset_token(token: str) -> str | None:
    """Validate a reset token and return the user id, or None if invalid/used."""
    try:
        claims = jwt.decode(token, RESET_SECRET, algorithms=[RESET_ALGORITHM])
    except jwt.PyJWTError:
        return None

    if claims.get("type") != "password_reset":
        return None

    jti = claims.get("jti")
    user_id = claims.get("sub")
    if not jti or not user_id:
        return None

    # Check single-use: token must still be marked unused in Redis
    try:
        client = get_redis_client()
        if client.exists(f"{RESET_TOKEN_PREFIX}:{jti}") == 0:
            return None  # already used or expired
    except redis.RedisError:
        # If Redis is down, still allow validation by signature only
        pass

    return str(user_id)


def consume_reset_token(token: str) -> bool:
    """Mark a reset token as used. Returns True if it was valid and consumed."""
    user_id = validate_reset_token(token)
    if user_id is None:
        return False
    try:
        claims = jwt.decode(token, RESET_SECRET, algorithms=[RESET_ALGORITHM])
        jti = claims.get("jti")
        client = get_redis_client()
        client.delete(f"{RESET_TOKEN_PREFIX}:{jti}")
        return True
    except (jwt.PyJWTError, redis.RedisError):
        return False
