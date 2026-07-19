"""Audit creation endpoints: multi-step intake, draft saving, and audit lifecycle."""
from __future__ import annotations

import json
import os
import uuid

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from fastapi.responses import StreamingResponse
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.ai_pipeline import AIError
from app.audit_lifecycle import AuditStatus, run_audit_pipeline
from app.auth.security import get_user_id_from_token
from app.db.base import SessionLocal
from app.models.audit import Audit
from app.models.business import Business
from app.models.subscription import Subscription
from app.models.uploaded_file import UploadedFile
from app.models.user import User
from app.schemas import AuditCreateRequest, AuditResponse
from app.storage import MAX_FILE_SIZE_BYTES, validate_file_size, validate_file_type

router = APIRouter(prefix="/audits", tags=["audits"])
bearer_scheme = HTTPBearer(auto_error=False)

# Plan tiers and their audit quotas (used to enforce creation limits).
PLAN_QUOTAS: dict[str, int] = {
    "free": 3,
    "pro": 25,
    "enterprise": 1000,
}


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


@router.post("", response_model=AuditResponse, status_code=status.HTTP_201_CREATED)
def create_audit(
    payload: AuditCreateRequest,
    user: User = Depends(get_current_user),
    session: Session = Depends(get_db),
) -> AuditResponse:
    # Enforce plan quota
    subscription = (
        session.query(Subscription)
        .filter(Subscription.user_id == user.id)
        .order_by(Subscription.created_at.desc())
        .first()
    )
    plan_status = subscription.plan_tier if subscription else "free"
    quota = PLAN_QUOTAS.get(plan_status, PLAN_QUOTAS["free"])

    existing_count = session.query(Audit).filter(Audit.user_id == user.id).count()
    if existing_count >= quota:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Audit quota reached for plan '{plan_status}'. Upgrade to create more audits.",
        )

    # Find or create a business for this user
    business = session.query(Business).filter(Business.user_id == user.id).first()
    if business is None:
        business = Business(
            user_id=user.id,
            name=user.full_name or user.email,
            industry=payload.industry,
        )
        session.add(business)
        session.flush()

    audit = Audit(
        user_id=user.id,
        business_id=str(business.id),
        status=payload.status,
        business_objective=payload.business_objective,
        primary_bottleneck=payload.primary_bottleneck,
        industry=payload.industry,
    )
    session.add(audit)
    session.commit()
    session.refresh(audit)

    return AuditResponse(
        id=str(audit.id),
        business_id=str(audit.business_id),
        status=audit.status,
        created_at=audit.created_at.isoformat(),
        updated_at=audit.updated_at.isoformat(),
    )


@router.post("/{audit_id}/files", status_code=status.HTTP_201_CREATED)
async def upload_audit_file(
    audit_id: str,
    file: UploadFile = File(...),
    user: User = Depends(get_current_user),
    session: Session = Depends(get_db),
) -> dict[str, str]:
    # Verify the audit belongs to the user
    audit = session.get(Audit, audit_id)
    if audit is None or audit.user_id != user.id:
        raise HTTPException(status_code=404, detail="Audit not found")

    # Server-side validation: type + size
    content = await file.read()
    if not validate_file_type(file.filename or "", file.content_type or ""):
        raise HTTPException(status_code=400, detail="Unsupported file type.")
    if not validate_file_size(len(content)):
        raise HTTPException(
            status_code=400,
            detail=f"File too large. Maximum size is {MAX_FILE_SIZE_BYTES // (1024 * 1024)} MB.",
        )

    # Persist metadata (storage_path is a logical path; real upload handled by storage layer)
    file_id = str(uuid.uuid4())
    storage_path = f"uploads/{user.id}/{audit_id}/{file_id}-{file.filename}"

    record = UploadedFile(
        user_id=user.id,
        audit_id=audit_id,
        filename=file.filename or "unnamed",
        content_type=file.content_type or "application/octet-stream",
        size_bytes=len(content),
        storage_path=storage_path,
    )
    session.add(record)
    session.commit()

    return {
        "id": file_id,
        "filename": record.filename,
        "storage_path": storage_path,
        "status": "uploaded",
    }


@router.post("/{audit_id}/process", status_code=status.HTTP_202_ACCEPTED)
def process_audit(
    audit_id: str,
    user: User = Depends(get_current_user),
    session: Session = Depends(get_db),
) -> dict[str, str]:
    """Trigger AI processing for an audit. Returns 202; progress via SSE."""
    audit = session.get(Audit, audit_id)
    if audit is None or audit.user_id != user.id:
        raise HTTPException(status_code=404, detail="Audit not found")
    if audit.status not in (AuditStatus.DRAFT.value, AuditStatus.FAILED.value):
        raise HTTPException(status_code=409, detail=f"Audit is already {audit.status}.")

    # Run synchronously here; in production this would be a Celery task.
    try:
        run_audit_pipeline(audit_id, session)
    except AIError as exc:
        raise HTTPException(status_code=502, detail=f"AI processing failed: {exc.message}")
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    return {"status": "completed", "audit_id": audit_id}


@router.get("/{audit_id}/stream")
def stream_audit_progress(
    audit_id: str,
    token: str | None = None,
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    session: Session = Depends(get_db),
) -> StreamingResponse:
    """Server-Sent Events stream reporting audit processing progress.

    Authentication accepts either the standard Bearer header or a `token`
    query parameter, because browser EventSource cannot set custom headers.
    """
    auth_token = credentials.credentials if credentials else token
    user_id = get_user_id_from_token(auth_token) if auth_token else None
    user = session.get(User, user_id) if user_id else None
    if user is None or not user.is_active:
        raise HTTPException(status_code=401, detail="Not authenticated")
    audit = session.get(Audit, audit_id)
    if audit is None or audit.user_id != user.id:
        raise HTTPException(status_code=404, detail="Audit not found")

    def event_stream():
        # Simple state-based progress events (real impl would poll a task backend)
        yield f"data: {json.dumps({'event': 'status', 'status': audit.status})}\n\n"
        if audit.status == AuditStatus.COMPLETED.value:
            yield f"data: {json.dumps({'event': 'done', 'status': 'completed'})}\n\n"
        elif audit.status == AuditStatus.FAILED.value:
            yield f"data: {json.dumps({'event': 'error', 'status': 'failed'})}\n\n"
        else:
            yield f"data: {json.dumps({'event': 'processing', 'status': audit.status})}\n\n"

    return StreamingResponse(event_stream(), media_type="text/event-stream")
