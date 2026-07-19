"""Audit lifecycle state machine and processing orchestration.

Defines valid status transitions and a function that runs the AI pipeline,
persists the resulting report, and updates audit status accordingly.
"""
from __future__ import annotations

from enum import Enum
from typing import Optional

from sqlalchemy.orm import Session

from app.ai_pipeline import AIError, generate_audit_analysis
from app.event_bus import emit_audit_completed, emit_audit_failed
from app.models.audit import Audit
from app.models.report import Report
from app.observability import track_posthog


class AuditStatus(str, Enum):
    DRAFT = "draft"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


# Allowed transitions: from -> set of valid next states
_TRANSITIONS: dict[AuditStatus, set[AuditStatus]] = {
    AuditStatus.DRAFT: {AuditStatus.PROCESSING, AuditStatus.FAILED},
    AuditStatus.PROCESSING: {AuditStatus.COMPLETED, AuditStatus.FAILED},
    AuditStatus.COMPLETED: {AuditStatus.PROCESSING},  # allow regeneration
    AuditStatus.FAILED: {AuditStatus.PROCESSING, AuditStatus.DRAFT},
}


def can_transition(current: str, target: str) -> bool:
    try:
        cur = AuditStatus(current)
        tgt = AuditStatus(target)
    except ValueError:
        return False
    return tgt in _TRANSITIONS.get(cur, set())


def transition(audit: Audit, target: AuditStatus, session: Session) -> None:
    if not can_transition(audit.status, target.value):
        raise ValueError(f"Invalid transition: {audit.status} -> {target.value}")
    audit.status = target.value
    session.add(audit)
    session.commit()


def run_audit_pipeline(audit_id: str, session: Session) -> Report:
    """Execute the AI pipeline for an audit and persist the report.

    Updates audit status to processing -> completed/failed.
    """
    audit = session.get(Audit, audit_id)
    if audit is None:
        raise ValueError("Audit not found")

    transition(audit, AuditStatus.PROCESSING, session)

    try:
        analysis = generate_audit_analysis(
            business_objective=audit.business_objective or "",
            primary_bottleneck=audit.primary_bottleneck or "",
            industry=audit.industry,
        )
    except AIError:
        transition(audit, AuditStatus.FAILED, session)
        emit_audit_failed(
            audit_id=str(audit.id),
            business_id=str(audit.business_id) if audit.business_id else "",
            user_id=str(audit.user_id),
        )
        track_posthog("audit_failed", distinct_id=str(audit.user_id), props={"audit_id": str(audit.id)})
        raise

    report = Report(
        audit_id=audit_id,
        ai_readiness_score=float(analysis.ai_readiness_score),
        executive_summary={"summary": analysis.executive_summary},
        recommendations={"opportunities": analysis.automation_opportunities},
        roi={
            "low": analysis.estimated_savings_low,
            "high": analysis.estimated_savings_high,
        },
        roadmap={
            "30_days": analysis.roadmap_30_days,
            "90_days": analysis.roadmap_90_days,
            "180_days": analysis.roadmap_180_days,
            "360_days": analysis.roadmap_360_days,
        },
    )
    session.add(report)
    session.commit()
    session.refresh(report)

    transition(audit, AuditStatus.COMPLETED, session)
    emit_audit_completed(
        audit_id=str(audit.id),
        business_id=str(audit.business_id) if audit.business_id else "",
        user_id=str(audit.user_id),
        report_id=str(report.id),
    )
    track_posthog("audit_completed", distinct_id=str(audit.user_id), props={"audit_id": str(audit.id)})
    return report
