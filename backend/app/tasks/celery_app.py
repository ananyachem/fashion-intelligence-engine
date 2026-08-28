"""Celery application + beat schedule for the daily pipeline."""

from __future__ import annotations

from celery import Celery
from celery.schedules import crontab

from app.config import settings

celery_app = Celery(
    "fashion_intelligence",
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend,
)

celery_app.conf.update(
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
)

# Run the full pipeline once a day at 06:00 UTC.
celery_app.conf.beat_schedule = {
    "daily-pipeline": {
        "task": "app.tasks.jobs.daily_pipeline",
        "schedule": crontab(hour=6, minute=0),
    },
}

# Ensure tasks are registered.
from app.tasks import jobs  # noqa: E402,F401
