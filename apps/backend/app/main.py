from fastapi import FastAPI

from app.config import settings
from app.logging import setup_logging
from app.middleware import setup_security_middleware
from app.observability import init_sentry
from app.routers.auth import router as auth_router
from app.routers.analytics import router as analytics_router
from app.routers.audits import router as audits_router
from app.routers.dashboard import router as dashboard_router
from app.routers.health import router as health_router
from app.routers.onboarding import router as onboarding_router
from app.routers.reports import router as reports_router
from app.routers.users import router as users_router
from app.routers.notifications import router as notifications_router
from app.routers.billing import router as billing_router
from app.routers.workspaces import router as workspaces_router
from app.routers.privacy import router as privacy_router

setup_logging()
init_sentry()

app = FastAPI(
    title=settings.project_name,
    description="API gateway for AuditIQ operations and platform services.",
    version="0.1.0",
)


@app.on_event("startup")
def _create_tables() -> None:
    """Ensure database tables exist on startup.

    In production this is handled by Alembic migrations; this is a safe
    idempotent fallback for local/dev and test runs (create_all only adds
    missing tables and never drops data).
    """
    from app.db.base import Base, engine
    from app import models  # noqa: F401  (registers all model metadata)

    Base.metadata.create_all(bind=engine)


setup_security_middleware(app)

app.include_router(health_router, prefix=settings.api_prefix)
app.include_router(users_router, prefix=settings.api_prefix)
app.include_router(auth_router, prefix=settings.api_prefix)
app.include_router(onboarding_router, prefix=settings.api_prefix)
app.include_router(dashboard_router, prefix=settings.api_prefix)
app.include_router(analytics_router, prefix=settings.api_prefix)
app.include_router(reports_router, prefix=settings.api_prefix)
app.include_router(audits_router, prefix=settings.api_prefix)
app.include_router(notifications_router, prefix=settings.api_prefix)
app.include_router(billing_router, prefix=settings.api_prefix)
app.include_router(workspaces_router, prefix=settings.api_prefix)
app.include_router(privacy_router, prefix=settings.api_prefix)


@app.get("/")
def root() -> dict[str, str]:
    return {"message": "Welcome to AuditIQ API"}
