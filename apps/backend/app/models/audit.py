from datetime import datetime, timezone

from sqlalchemy import DateTime, ForeignKey, String, Text, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.business import Business
from app.models.user import User


class Audit(Base):
    __tablename__ = "audits"

    id: Mapped[str] = mapped_column(Uuid(as_uuid=False), primary_key=True, default=lambda: str(__import__("uuid").uuid4()))
    business_id: Mapped[str] = mapped_column(
        Uuid(as_uuid=False), ForeignKey("businesses.id", ondelete="CASCADE"), nullable=False, index=True
    )
    user_id: Mapped[str] = mapped_column(
        Uuid(as_uuid=False), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    status: Mapped[str] = mapped_column(String(50), default="draft", nullable=False, index=True)
    business_objective: Mapped[str | None] = mapped_column(Text, nullable=True)
    primary_bottleneck: Mapped[str | None] = mapped_column(Text, nullable=True)
    industry: Mapped[str | None] = mapped_column(String(255), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    business: Mapped[Business] = relationship(back_populates="audits")
    user: Mapped[User] = relationship(back_populates="audits")
    reports: Mapped[list["Report"]] = relationship(back_populates="audit", cascade="all, delete-orphan")
    uploaded_files: Mapped[list["UploadedFile"]] = relationship(back_populates="audit", cascade="all, delete-orphan")
