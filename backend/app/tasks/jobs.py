"""Celery task definitions."""

from __future__ import annotations

from app.database import SessionLocal, init_db
from app.pipeline.collect import collect_signals
from app.pipeline.orchestrator import run_full_pipeline
from app.tasks.celery_app import celery_app
from app.utils.logging import get_logger

log = get_logger("tasks")


@celery_app.task(name="app.tasks.jobs.daily_pipeline", bind=True, max_retries=2)
def daily_pipeline(self):
    """Full daily run: collect -> normalize -> AI -> graph -> trends -> opps -> products."""
    init_db()
    db = SessionLocal()
    try:
        return run_full_pipeline(db, collect=True)
    except Exception as exc:  # noqa: BLE001
        log.exception("daily pipeline failed")
        raise self.retry(exc=exc, countdown=60)
    finally:
        db.close()


@celery_app.task(name="app.tasks.jobs.collect_only")
def collect_only(platform: str | None = None):
    init_db()
    db = SessionLocal()
    try:
        return {"collected": collect_signals(db, platform=platform)}
    finally:
        db.close()
