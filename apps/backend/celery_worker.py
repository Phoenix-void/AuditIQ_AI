from __future__ import annotations

import os

from celery import Celery

from app.config import settings

celery_app = Celery(
    "auditiq_workers",
    broker=settings.redis_url,
    backend=settings.redis_url,
    include=["app.workers.tasks"],
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    task_time_limit=300,
    task_soft_time_limit=270,
    worker_prefetch_multiplier=1,
    worker_max_tasks_per_child=100,
)


@celery_app.task(bind=True, queue="auditiq:audit")
def process_audit_task(self, audit_id: str, payload: dict | None = None) -> dict:
    from app.workers.tasks import process_audit_job

    return process_audit_job(audit_id=audit_id, payload=payload)


if __name__ == "__main__":
    celery_app.start()