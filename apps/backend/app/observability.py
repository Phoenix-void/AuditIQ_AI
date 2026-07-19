"""Observability helpers: Sentry error monitoring and PostHog analytics.

Both integrations are optional and degrade gracefully when keys are absent
(local development). Sentry captures backend exceptions; PostHog forwards
product funnel events for dashboards and reporting.
"""
from __future__ import annotations

from typing import Any, Optional

from app.config import settings
from app.logging import ai_logger, AI


def init_sentry() -> bool:
    """Initialize Sentry if a DSN is configured. Returns True if enabled."""
    if not settings.sentry_dsn:
        return False
    try:
        import sentry_sdk  # type: ignore

        sentry_sdk.init(dsn=settings.sentry_dsn, traces_sample_rate=0.1, environment=settings.app_env)
        return True
    except Exception as exc:  # noqa: BLE001
        ai_logger.log(AI, "sentry_init_failed", extra={"error": str(exc)})
        return False


def capture_exception(exc: Exception) -> None:
    """Capture an exception in Sentry if enabled."""
    if not settings.sentry_dsn:
        return
    try:
        import sentry_sdk  # type: ignore

        sentry_sdk.capture_exception(exc)
    except Exception:  # noqa: BLE001
        pass


def track_posthog(event: str, distinct_id: Optional[str] = None, props: Optional[dict[str, Any]] = None) -> None:
    """Forward a product analytics event to PostHog if configured."""
    if not settings.posthog_api_key:
        # Local dev: log the event for visibility
        ai_logger.log(AI, "posthog_event", extra={"event": event, "distinct_id": distinct_id, "props": props or {}})
        return
    try:
        from posthog import Posthog  # type: ignore

        client = Posthog(project_api_key=settings.posthog_api_key, host=settings.posthog_host)
        client.capture(distinct_id=distinct_id or "anonymous", event=event, properties=props or {})
    except Exception as exc:  # noqa: BLE001
        ai_logger.log(AI, "posthog_failed", extra={"error": str(exc)})
