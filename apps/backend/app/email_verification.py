"""Email verification token generation and validation.

Uses signed, single-use tokens (similar to password reset) to confirm
a user's email address during registration or re-verification.
"""
from __future__ import annotations

import secrets
from datetime import datetime, timedelta, timezone
from typing import Any

import jwt
import redis

from app.config import settings

VERIFY_SECRET = settings.supabase_service_role_key or "auditiq-verify-dev-secret"
VERIFY_ALGORITHM = "HS256"
VERIFY_TOKEN_EXPIRE_MINUTES = 1440  # 24 hours
VERIFY_TOKEN_PREFIX = "emailverify"


def get_redis_client() -> redis.Redis:
    return redis.Redis.from_url(settings.redis_url, decode_responses=True)


def generate_verification_token(user_id: str) -> str:
    """Generate a single-use email verification token."""
    expire = datetime.now(timezone.utc) + timedelta(minutes=VERIFY_TOKEN_EXPIRE_MINUTES)
    jti = secrets.token_urlsafe(16)
    to_encode: dict[str, Any] = {
        "sub": user_id,
        "exp": expire,
        "type": "email_verify",
        "jti": jti,
    }
    token = jwt.encode(to_encode, VERIFY_SECRET, algorithm=VERIFY_ALGORITHM)
    try:
        client = get_redis_client()
        client.set(f"{VERIFY_TOKEN_PREFIX}:{jti}", user_id, ex=VERIFY_TOKEN_EXPIRE_MINUTES * 60)
    except redis.RedisError:
        pass
    return token


def validate_verification_token(token: str) -> str | None:
    """Validate a verification token and return the user id, or None."""
    try:
        claims = jwt.decode(token, VERIFY_SECRET, algorithms=[VERIFY_ALGORITHM])
    except jwt.PyJWTError:
        return None

    if claims.get("type") != "email_verify":
        return None

    jti = claims.get("jti")
    user_id = claims.get("sub")
    if not jti or not user_id:
        return None

    try:
        client = get_redis_client()
        if client.exists(f"{VERIFY_TOKEN_PREFIX}:{jti}") == 0:
            return None
    except redis.RedisError:
        pass

    return str(user_id)


def consume_verification_token(token: str) -> bool:
    """Mark a verification token as used. Returns True if valid and consumed."""
    user_id = validate_verification_token(token)
    if user_id is None:
        return False
    try:
        claims = jwt.decode(token, VERIFY_SECRET, algorithms=[VERIFY_ALGORITHM])
        jti = claims.get("jti")
        client = get_redis_client()
        client.delete(f"{VERIFY_TOKEN_PREFIX}:{jti}")
        return True
    except (jwt.PyJWTError, redis.RedisError):
        return False
