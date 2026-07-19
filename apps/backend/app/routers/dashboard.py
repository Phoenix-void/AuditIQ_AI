"""Dashboard endpoints: summary metrics, audit listing, and empty states."""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.auth.security import get_user_id_from_token
from app.db.base import SessionLocal
from app.models.audit import Audit
from app.models.subscription import Subscription
from app.models.user import User
from app.schemas import AuditListResponse, AuditListItem, DashboardSummaryResponse

router = APIRouter(prefix="/dashboard", tags=["dashboard"])
bearer_scheme = HTTPBearer(auto_error=False)

# Plan tiers and their audit quotas (used for usage limits in the dashboard).
PLAN_QUOTAS: dict[str, int] = {
    "free": 3,
    "pro": 25,
    "enterprise": 1000,
}


def get_db() -> Session:
    """Yield a database session for the request lifecycle."""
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


@router.get("/summary", response_model=DashboardSummaryResponse)
def get_dashboard_summary(
    user: User = Depends(get_current_user),
    session: Session = Depends(get_db),
) -> DashboardSummaryResponse:
    audits = session.query(Audit).filter(Audit.user_id == user.id).all()
    completed = sum(1 for a in audits if a.status == "completed")
    drafts = sum(1 for a in audits if a.status == "draft")

    subscription = (
        session.query(Subscription)
        .filter(Subscription.user_id == user.id)
        .order_by(Subscription.created_at.desc())
        .first()
    )
    plan_status = subscription.plan_tier if subscription else "free"
    quota = PLAN_QUOTAS.get(plan_status, PLAN_QUOTAS["free"])

    # Estimated savings: a simple heuristic of $12k per completed audit.
    estimated_savings = completed * 12000

    return DashboardSummaryResponse(
        completed_audits=completed,
        draft_audits=drafts,
        total_audits=len(audits),
        estimated_savings=estimated_savings,
        plan_status=plan_status,
        audit_quota=quota,
        audits_used=len(audits),
    )


@router.get("/audits", response_model=AuditListResponse)
def list_audits(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    status_filter: str | None = Query(default=None, alias="status"),
    search: str | None = Query(default=None),
    sort: str = Query("updated_at", pattern="^(created_at|updated_at)$"),
    user: User = Depends(get_current_user),
    session: Session = Depends(get_db),
) -> AuditListResponse:
    query = session.query(Audit).filter(Audit.user_id == user.id)

    if status_filter:
        query = query.filter(Audit.status == status_filter)

    if search:
        # Search across business name via join; fallback to id match.
        query = query.join(Audit.business).filter(
            (Audit.business.has(name=search)) | (Audit.id.ilike(f"%{search}%"))
        )

    total = query.count()
    total_pages = max(1, (total + page_size - 1) // page_size)

    order_col = Audit.updated_at if sort == "updated_at" else Audit.created_at
    items = (
        query.order_by(order_col.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )

    return AuditListResponse(
        items=[
            AuditListItem(
                id=str(a.id),
                business_id=str(a.business_id),
                status=a.status,
                created_at=a.created_at.isoformat(),
                updated_at=a.updated_at.isoformat(),
                report_id=str(a.reports[0].id) if a.reports else None,
            )
            for a in items
        ],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages,
    )
