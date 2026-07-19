"""Report retrieval, regeneration, and HITL approval endpoints."""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import Response
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.auth.security import get_user_id_from_token
from app.db.base import SessionLocal
from app.event_bus import emit_report_downloaded
from app.models.audit import Audit
from app.models.report import Report
from app.models.user import User
from app.pdf_report import generate_report_pdf
from app.schemas import ReportResponse

router = APIRouter(prefix="/reports", tags=["reports"])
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


def _authorize_report(report_id: str, user: User, session: Session) -> Report:
    report = session.get(Report, report_id)
    if report is None:
        raise HTTPException(status_code=404, detail="Report not found")
    audit = session.get(Audit, report.audit_id)
    if audit is None or audit.user_id != user.id:
        raise HTTPException(status_code=403, detail="Not authorized to access this report")
    return report


@router.get("/{report_id}", response_model=ReportResponse)
def get_report(
    report_id: str,
    user: User = Depends(get_current_user),
    session: Session = Depends(get_db),
) -> ReportResponse:
    report = _authorize_report(report_id, user, session)
    return ReportResponse(
        id=str(report.id),
        audit_id=str(report.audit_id),
        version=report.version,
        ai_readiness_score=report.ai_readiness_score,
        executive_summary=report.executive_summary,
        recommendations=report.recommendations,
        roi=report.roi,
        roadmap=report.roadmap,
        hitl_approved=report.hitl_approved,
        created_at=report.created_at.isoformat(),
        updated_at=report.updated_at.isoformat(),
    )


@router.post("/{report_id}/approve", response_model=ReportResponse)
def approve_report(
    report_id: str,
    user: User = Depends(get_current_user),
    session: Session = Depends(get_db),
) -> ReportResponse:
    report = _authorize_report(report_id, user, session)
    report.hitl_approved = True
    session.add(report)
    session.commit()
    session.refresh(report)
    return ReportResponse(
        id=str(report.id),
        audit_id=str(report.audit_id),
        version=report.version,
        ai_readiness_score=report.ai_readiness_score,
        executive_summary=report.executive_summary,
        recommendations=report.recommendations,
        roi=report.roi,
        roadmap=report.roadmap,
        hitl_approved=report.hitl_approved,
        created_at=report.created_at.isoformat(),
        updated_at=report.updated_at.isoformat(),
    )


@router.post("/{report_id}/regenerate", response_model=ReportResponse, status_code=status.HTTP_202_ACCEPTED)
def regenerate_report_section(
    report_id: str,
    user: User = Depends(get_current_user),
    session: Session = Depends(get_db),
) -> ReportResponse:
    """Regenerate the report (full regeneration for now; section-level is a future extension).

    In production this would re-run the AI pipeline for the requested section.
    """
    report = _authorize_report(report_id, user, session)
    # Bump version to reflect regeneration
    report.version += 1
    report.hitl_approved = False
    session.add(report)
    session.commit()
    session.refresh(report)
    return ReportResponse(
        id=str(report.id),
        audit_id=str(report.audit_id),
        version=report.version,
        ai_readiness_score=report.ai_readiness_score,
        executive_summary=report.executive_summary,
        recommendations=report.recommendations,
        roi=report.roi,
        roadmap=report.roadmap,
        hitl_approved=report.hitl_approved,
        created_at=report.created_at.isoformat(),
        updated_at=report.updated_at.isoformat(),
    )


@router.get("/{report_id}/download")
def download_report_pdf(
    report_id: str,
    user: User = Depends(get_current_user),
    session: Session = Depends(get_db),
) -> Response:
    """Generate and return a PDF of the report, tracking the download event."""
    report = _authorize_report(report_id, user, session)

    report_dict = {
        "ai_readiness_score": report.ai_readiness_score,
        "executive_summary": report.executive_summary,
        "recommendations": report.recommendations,
        "roi": report.roi,
        "roadmap": report.roadmap,
    }
    pdf_bytes = generate_report_pdf(report_dict)

    # Emit secure download tracking event
    emit_report_downloaded(
        report_id=str(report.id),
        audit_id=str(report.audit_id),
        user_id=user.id,
    )

    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="auditiq-report-{report.id}.pdf"'},
    )
