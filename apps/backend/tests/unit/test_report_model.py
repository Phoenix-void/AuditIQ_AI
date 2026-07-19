from datetime import datetime

from app.db.base import SessionLocal, init_db
from app.models.audit import Audit
from app.models.business import Business
from app.models.report import Report
from app.models.user import User


def test_report_model_fields() -> None:
    init_db()
    session = SessionLocal()
    try:
        user = User(email="report-owner@example.com", hashed_password="hash")
        session.add(user)
        session.commit()
        session.refresh(user)

        business = Business(user_id=user.id, name="Report Business")
        session.add(business)
        session.commit()
        session.refresh(business)

        audit = Audit(business_id=business.id, user_id=user.id)
        session.add(audit)
        session.commit()
        session.refresh(audit)

        report = Report(
            audit_id=audit.id,
            version=2,
            business_health_score=85.5,
            ai_readiness_score=72.0,
            automation_score=68.5,
            industry_benchmark=75.0,
            executive_summary={"summary": "Test summary"},
            recommendations={"items": [{"confidence": 0.95}]},
            roi={"savings": 50000},
            roadmap={"phases": ["30-day", "90-day"]},
            hitl_approved=True,
        )
        session.add(report)
        session.commit()
        session.refresh(report)

        # Verify all ERD fields are present
        assert report.id is not None
        assert report.audit_id == audit.id
        assert report.version == 2
        assert report.business_health_score == 85.5
        assert report.ai_readiness_score == 72.0
        assert report.automation_score == 68.5
        assert report.industry_benchmark == 75.0
        assert report.executive_summary == {"summary": "Test summary"}
        assert report.recommendations == {"items": [{"confidence": 0.95}]}
        assert report.roi == {"savings": 50000}
        assert report.roadmap == {"phases": ["30-day", "90-day"]}
        assert report.hitl_approved is True
        assert isinstance(report.created_at, datetime)
        assert isinstance(report.updated_at, datetime)
    finally:
        session.close()


def test_report_defaults() -> None:
    init_db()
    session = SessionLocal()
    try:
        user = User(email="report-default@example.com", hashed_password="hash")
        session.add(user)
        session.commit()
        session.refresh(user)

        business = Business(user_id=user.id, name="Default Report Business")
        session.add(business)
        session.commit()
        session.refresh(business)

        audit = Audit(business_id=business.id, user_id=user.id)
        session.add(audit)
        session.commit()
        session.refresh(audit)

        report = Report(audit_id=audit.id)
        session.add(report)
        session.commit()
        session.refresh(report)

        # Verify defaults
        assert report.version == 1
        assert report.hitl_approved is False
    finally:
        session.close()


def test_report_cascade_delete() -> None:
    init_db()
    session = SessionLocal()
    try:
        user = User(email="report-cascade@example.com", hashed_password="hash")
        session.add(user)
        session.commit()
        session.refresh(user)

        business = Business(user_id=user.id, name="Cascade Report Business")
        session.add(business)
        session.commit()
        session.refresh(business)

        audit = Audit(business_id=business.id, user_id=user.id)
        session.add(audit)
        session.commit()
        session.refresh(audit)

        report = Report(audit_id=audit.id)
        session.add(report)
        session.commit()
        session.refresh(report)
        report_id = report.id

        # Delete audit should cascade delete report
        session.delete(audit)
        session.commit()

        deleted = session.get(Report, report_id)
        assert deleted is None
    finally:
        session.close()
