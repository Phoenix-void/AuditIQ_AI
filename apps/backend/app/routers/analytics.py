"""Funnel analytics ingestion endpoint.

Receives client-side funnel events (landing view, registration start, etc.)
and records them via the analytics service. Designed to be cheap and resilient:
failures are swallowed so analytics never blocks the user experience.
"""
from __future__ import annotations

from fastapi import APIRouter, status

from app.analytics import FunnelEvent, track_event
from app.observability import track_posthog
from app.schemas import FunnelEventRequest

router = APIRouter(prefix="/analytics", tags=["analytics"])

# Map incoming client event names to the canonical FunnelEvent enum.
_EVENT_ALIASES: dict[str, FunnelEvent] = {
    "landing_viewed": FunnelEvent.REGISTRATION_STARTED,  # landing is top of funnel
    "registration_started": FunnelEvent.REGISTRATION_STARTED,
    "registration_completed": FunnelEvent.REGISTRATION_COMPLETED,
    "onboarding_started": FunnelEvent.ONBOARDING_STARTED,
    "onboarding_completed": FunnelEvent.ONBOARDING_COMPLETED,
    "first_audit_started": FunnelEvent.FIRST_AUDIT_STARTED,
    "first_audit_completed": FunnelEvent.FIRST_AUDIT_COMPLETED,
}


@router.post("/funnel", status_code=status.HTTP_202_ACCEPTED)
def record_funnel_event(payload: FunnelEventRequest) -> dict[str, str]:
    event = _EVENT_ALIASES.get(payload.event, FunnelEvent.REGISTRATION_STARTED)
    track_event(
        event=event,
        step=payload.step,
        metadata=payload.metadata,
    )
    track_posthog(
        event=payload.event,
        distinct_id=payload.metadata.get("user_id") if payload.metadata else None,
        props=payload.metadata,
    )
    return {"status": "accepted"}
