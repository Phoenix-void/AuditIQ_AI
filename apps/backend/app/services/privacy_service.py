"""Privacy and compliance service: data access logging and user data deletion.

Supports GDPR/CCPA data subject requests by logging sensitive access and
providing a hard-delete flow for a user's personal data.
"""
from __future__ import annotations

from typing import Optional

from sqlalchemy.orm import Session

from app.logging import security_logger, SECURITY
from app.models.audit import Audit
from app.models.business import Business
from app.models.data_access_log import DataAccessLog
from app.models.report import Report
from app.models.subscription import Subscription
from app.models.uploaded_file import UploadedFile
from app.models.user import User
from app.models.webhook import Webhook
from app.models.workspace import Workspace, WorkspaceMember


def log_data_access(
    session: Session,
    action_type: str,
    resource_accessed: str,
    user_id: Optional[str] = None,
    ip_address: Optional[str] = None,
    user_agent: Optional[str] = None,
) -> None:
    """Record a sensitive data access event for audit/compliance review."""
    entry = DataAccessLog(
        user_id=user_id,
        action_type=action_type,
        resource_accessed=resource_accessed,
        ip_address=ip_address,
        user_agent=user_agent,
    )
    session.add(entry)
    session.commit()
    security_logger.log(
        SECURITY,
        "data_access",
        extra={
            "action_type": action_type,
            "resource": resource_accessed,
            "user_id": user_id,
            "ip": ip_address,
        },
    )


def delete_user_data(session: Session, user_id: str) -> dict[str, int]:
    """Permanently delete a user's personal data (GDPR/CCPA erasure).

    Returns a count of deleted records per category. Related child records
    are removed via cascade rules where configured; this function also
    explicitly deletes records without cascade (e.g. workspace memberships).
    """
    counts: dict[str, int] = {}

    # Explicitly delete records not covered by cascade
    counts["workspace_members"] = (
        session.query(WorkspaceMember).filter(WorkspaceMember.user_id == user_id).delete()
    )
    counts["uploaded_files"] = (
        session.query(UploadedFile).filter(UploadedFile.user_id == user_id).delete()
    )
    counts["data_access_logs"] = (
        session.query(DataAccessLog).filter(DataAccessLog.user_id == user_id).delete()
    )
    counts["webhooks"] = session.query(Webhook).filter(Webhook.user_id == user_id).delete()
    counts["subscriptions"] = (
        session.query(Subscription).filter(Subscription.user_id == user_id).delete()
    )

    # Audits (cascade deletes reports + files)
    counts["audits"] = session.query(Audit).filter(Audit.user_id == user_id).delete()

    # Businesses owned by the user
    counts["businesses"] = session.query(Business).filter(Business.user_id == user_id).delete()

    # Finally the user record (cascade handles remaining children)
    counts["user"] = session.query(User).filter(User.id == user_id).delete()

    session.commit()
    return counts
