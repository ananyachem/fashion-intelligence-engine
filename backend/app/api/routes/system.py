"""Production observability endpoints: collector health + trend validation."""

from __future__ import annotations

from typing import Literal

from fastapi import APIRouter, Depends, Query
from sqlalchemy import desc, func, select
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
from app.models import CollectorRun, TrendValidation
from app.schemas import CollectorHealthOut, TrendValidationOut

router = APIRouter()


@router.get("/collectors/health", response_model=list[CollectorHealthOut])
def collectors_health(db: Session = Depends(get_db)):
    """Latest run per collector — is each source LIVE or falling back?"""
    # newest run id per platform
    latest = (
        select(CollectorRun.platform, func.max(CollectorRun.ran_at).label("mx"))
        .group_by(CollectorRun.platform)
        .subquery()
    )
    rows = db.scalars(
        select(CollectorRun)
        .join(
            latest,
            (CollectorRun.platform == latest.c.platform)
            & (CollectorRun.ran_at == latest.c.mx),
        )
        .order_by(CollectorRun.platform)
    ).all()
    return rows


@router.get("/collectors/summary")
def collectors_summary(db: Session = Depends(get_db)):
    """One-glance reliability summary for dashboards/SLAs."""
    latest = (
        select(CollectorRun.platform, func.max(CollectorRun.ran_at).label("mx"))
        .group_by(CollectorRun.platform)
        .subquery()
    )
    rows = db.scalars(
        select(CollectorRun).join(
            latest,
            (CollectorRun.platform == latest.c.platform)
            & (CollectorRun.ran_at == latest.c.mx),
        )
    ).all()
    total = len(rows)
    live = sum(1 for r in rows if r.live)
    return {
        "collectors": total,
        "live": live,
        "fallback": total - live,
        "live_pct": round(100 * live / total, 1) if total else 0.0,
        "strict_live": settings.strict_live,
        "live_collectors_enabled": settings.enable_live_collectors,
    }


@router.get("/validation", response_model=list[TrendValidationOut])
def trend_validation(
    status: Literal["validated", "emerging", "unconfirmed", "noise"] | None = Query(
        None, description="validated/emerging/unconfirmed/noise"
    ),
    level: str | None = Query(None),
    limit: int = Query(100, ge=1, le=500),
    db: Session = Depends(get_db),
):
    """Validation verdicts for trends, strongest first."""
    stmt = select(TrendValidation)
    if status:
        stmt = stmt.where(TrendValidation.status == status)
    if level:
        stmt = stmt.where(TrendValidation.level == level)
    stmt = stmt.order_by(desc(TrendValidation.confidence)).limit(limit)
    return db.scalars(stmt).all()


@router.get("/validation/summary")
def validation_summary(db: Session = Depends(get_db)):
    """Counts per validation status."""
    rows = db.execute(
        select(TrendValidation.status, func.count(TrendValidation.id)).group_by(
            TrendValidation.status
        )
    ).all()
    counts = {status: int(n) for status, n in rows}
    return {
        "validated": counts.get("validated", 0),
        "emerging": counts.get("emerging", 0),
        "unconfirmed": counts.get("unconfirmed", 0),
        "noise": counts.get("noise", 0),
        "total": sum(counts.values()),
    }
