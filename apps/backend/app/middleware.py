from __future__ import annotations

import time
from typing import Callable

from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse

from app.config import settings

# Security headers applied to all responses
SECURITY_HEADERS = {
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
    "X-XSS-Protection": "1; mode=block",
    "Strict-Transport-Security": "max-age=31536000; includeSubDomains",
    "Content-Security-Policy": "default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; img-src 'self' data: https:; font-src 'self' data:; connect-src 'self'",
    "Referrer-Policy": "strict-origin-when-cross-origin",
    "Permissions-Policy": "geolocation=(), microphone=(), camera=()",
}

# Maximum request size (10MB)
MAX_REQUEST_SIZE = 10 * 1024 * 1024

# Allowed hosts
ALLOWED_HOSTS = {
    "localhost",
    "127.0.0.1",
    "auditiq.com",
    "www.auditiq.com",
    "api.auditiq.com",
}

# CORS configuration
CORS_ORIGINS = {
    "http://localhost:5173",  # Frontend dev server
    "http://localhost:3000",
    "https://auditiq.com",
    "https://www.auditiq.com",
    "https://app.auditiq.com",
}


class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    """Add security headers to all responses."""

    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        response = await call_next(request)
        for header, value in SECURITY_HEADERS.items():
            response.headers[header] = value
        return response


class RequestSizeLimitMiddleware(BaseHTTPMiddleware):
    """Limit request body size to prevent abuse."""

    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        content_length = request.headers.get("content-length")
        if content_length and int(content_length) > MAX_REQUEST_SIZE:
            return JSONResponse(
                status_code=413,
                content={"detail": "Request entity too large"},
            )
        return await call_next(request)


class TrustedHostMiddleware(BaseHTTPMiddleware):
    """Validate that the request host is in the allowed list."""

    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        host = request.headers.get("host", "").split(":")[0]
        if host and host not in ALLOWED_HOSTS:
            return JSONResponse(
                status_code=400,
                content={"detail": "Invalid host header"},
            )
        return await call_next(request)


def setup_security_middleware(app: FastAPI) -> None:
    """Configure all security middleware for the application."""
    # CORS
    app.add_middleware(
        CORSMiddleware,
        allow_origins=list(CORS_ORIGINS),
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
        allow_headers=["*"],
        expose_headers=["*"],
        max_age=600,
    )

    # Security headers
    app.add_middleware(SecurityHeadersMiddleware)

    # Request size limit
    app.add_middleware(RequestSizeLimitMiddleware)

    # Trusted hosts (only in production)
    if settings.app_env == "production":
        app.add_middleware(TrustedHostMiddleware)
