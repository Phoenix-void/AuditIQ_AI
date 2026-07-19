"""Privacy and security endpoints: data access logging and erasure requests."""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.auth.security import get_user_id_from_token
from app.db.base import SessionLocal
from app.models.user import User
from app.services.privacy_service import delete_user_data, log_data_access

router = APIRouter(prefix="/privacy", tags=["privacy"])
bearer_scheme = HTTPBearer(auto_error=False)


def get_db() -> Session:
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    session: Session = Depends(get_db),
) -> User:
    if credentials is None:
        raise HTTPException(status_code=401, detail="Not authenticated")
    user_id = get_user_id_from_token(credentials.credentials)
    if user_id is None:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    user = session.get(User, user_id)
    if user is None or not user.is_active:
        raise HTTPException(status_code=401, detail="User not found or inactive")
    return user


@router.post("/log-access")
def record_data_access(
    payload: dict,
    request: Request,
    user: User = Depends(get_current_user),
    session: Session = Depends(get_db),
) -> dict:
    """Record a sensitive data access event (reports, files, profile)."""
    log_data_access(
        session=session,
        action_type=payload.get("action_type", "read"),
        resource_accessed=payload.get("resource", "unknown"),
        user_id=user.id,
        ip_address=request.client.host if request.client else None,
        user_agent=request.headers.get("user-agent"),
    )
    return {"status": "logged"}


@router.delete("/me")
def delete_my_data(
    user: User = Depends(get_current_user), session: Session = Depends(get_db)
) -> dict:
    """Permanently delete the current user's personal data (GDPR/CCPA)."""
    counts = delete_user_data(session, user.id)
    return {"status": "deleted", "counts": counts}
