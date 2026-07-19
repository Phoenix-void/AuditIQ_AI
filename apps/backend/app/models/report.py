from datetime import datetime, timezone

from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, Uuid, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.audit import Audit


class Report(Base):
    __tablename__ = "reports"

    id: Mapped[str] = mapped_column(Uuid(as_uuid=False), primary_key=True, default=lambda: str(__import__("uuid").uuid4()))
    audit_id: Mapped[str] = mapped_column(
        Uuid(as_uuid=False), ForeignKey("audits.id", ondelete="CASCADE"), nullable=False, index=True
    )
    version: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    business_health_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    ai_readiness_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    automation_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    industry_benchmark: Mapped[float | None] = mapped_column(Float, nullable=True)
    executive_summary: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    recommendations: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    roi: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    roadmap: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    hitl_approved: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    audit: Mapped[Audit] = relationship(back_populates="reports")
