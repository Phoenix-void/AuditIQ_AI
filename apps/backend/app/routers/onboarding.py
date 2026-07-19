"""Onboarding persistence endpoints.

Persists onboarding data (industry, company size, pain points, preferences)
to the user profile and a linked business record so the first audit can be
generated with context.
"""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.analytics import FunnelEvent, track_event
from app.audit_trail import AuditAction, log_audit_event
from app.auth.security import decode_token
from app.db.base import SessionLocal
from app.models.business import Business
from app.models.user import User
from app.schemas import OnboardingRequest, OnboardingResponse

router = APIRouter(prefix="/onboarding", tags=["onboarding"])


def get_session() -> Session:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def _get_user_from_token(token: str, session: Session) -> User:
    try:
        claims = decode_token(token)
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid token")
    user = session.get(User, claims.get("sub"))
    if user is None:
        raise HTTPException(status_code=401, detail="User not found")
    return user


@router.post("", response_model=OnboardingResponse, status_code=status.HTTP_201_CREATED)
def complete_onboarding(
    payload: OnboardingRequest,
    token: str | None = None,
    session: Session = Depends(get_session),
) -> OnboardingResponse:
    """Persist onboarding data to the user and create a business record."""
    # In production the token comes from the Authorization header; for the
    # local/dev flow we accept it as a query/body param fallback.
    user = _get_user_from_token(token or "", session)

    # Create or update a business record for this user
    business = session.query(Business).filter(Business.user_id == user.id).first()
    if business is None:
        business = Business(user_id=user.id, name=f"{user.full_name or user.email}'s Business")
        session.add(business)

    business.industry = payload.industry
    business.business_type = payload.business_type
    business.employee_count = payload.employee_count
    business.revenue_range = payload.revenue_range
    business.country = payload.country
    business.website_url = payload.website_url
    business.description = payload.description

    # Store pain points / preferences in description or a JSON column if available
    if payload.pain_points:
        extra = business.description or ""
        pain_text = "; ".join(payload.pain_points)
        business.description = f"{extra}\nPain points: {pain_text}".strip()

    session.commit()
    session.refresh(business)

    log_audit_event(
        action=AuditAction.BUSINESS_CREATED,
        user_id=str(user.id),
        resource="onboarding",
    )
    track_event(
        event=FunnelEvent.ONBOARDING_COMPLETED,
        user_id=str(user.id),
        metadata={"industry": payload.industry, "employee_count": payload.employee_count},
    )

    return OnboardingResponse(user_id=str(user.id), business_id=str(business.id))
