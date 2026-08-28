"""Pipeline control + dashboard overview endpoints."""

from __future__ import annotations

from datetime import timedelta

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.collectors import available_platforms
from app.config import settings
from app.database import get_db
from app.models import (
    Competitor,
    FashionSignal,
    Opportunity,
    Product,
    RawSignal,
    TrendScore,
)
from app.models.base import utcnow
from app.pipeline.collect import collect_signals
from app.pipeline.orchestrator import run_full_pipeline
from app.schemas import PipelineResult

router = APIRouter()


@router.post("/collect")
def run_collection(
    platform: str | None = Query(None, description="Limit to one platform"),
    db: Session = Depends(get_db),
):
    """Phase 1 only: fetch + store raw signals."""
    count = collect_signals(db, platform=platform)
    return {"collected": count, "platform": platform or "all"}


@router.post("/run", response_model=PipelineResult)
def run_pipeline(
    collect: bool = Query(True, description="Run collectors first"),
    platform: str | None = Query(None),
    db: Session = Depends(get_db),
):
    """Run the full analysis pipeline (Phases 1–7, 9)."""
    return run_full_pipeline(db, collect=collect, platform=platform)


@router.get("/overview")
def overview(db: Session = Depends(get_db)):
    """Dashboard top-card metrics."""
    total_signals = db.scalar(select(func.count(RawSignal.id))) or 0
    normalized = db.scalar(select(func.count(FashionSignal.id))) or 0

    emerging = (
        db.scalar(
            select(func.count(TrendScore.id)).where(
                TrendScore.trend_stage.in_(["early", "rising"])
            )
        )
        or 0
    )

    # fastest growing categories (exclude "unknown" for clarity)
    cat_rows = db.execute(
        select(FashionSignal.category, func.count(FashionSignal.id))
        .where(FashionSignal.category != "unknown")
        .group_by(FashionSignal.category)
        .order_by(func.count(FashionSignal.id).desc())
        .limit(5)
    ).all()

    top_aesthetic = db.scalar(
        select(TrendScore.label)
        .where(TrendScore.level == "aesthetic")
        .order_by(TrendScore.trend_score.desc())
        .limit(1)
    )
    top_color = db.scalar(
        select(TrendScore.label)
        .where(TrendScore.level == "color")
        .order_by(TrendScore.trend_score.desc())
        .limit(1)
    )

    opportunities = db.scalar(select(func.count(Opportunity.id))) or 0
    products = db.scalar(select(func.count(Product.id))) or 0
    competitors = db.scalar(select(func.count(Competitor.id))) or 0

    return {
        "total_signals": total_signals,
        "normalized_signals": normalized,
        "emerging_trends": emerging,
        "top_categories": [{"category": c, "count": n} for c, n in cat_rows],
        "top_aesthetic": top_aesthetic,
        "top_color": top_color,
        "opportunities": opportunities,
        "products": products,
        "competitors": competitors,
        "ai_enabled": settings.ai_enabled,
        "live_collectors": settings.enable_live_collectors,
        "platforms": available_platforms(),
    }


@router.get("/platform-comparison")
def platform_comparison(db: Session = Depends(get_db)):
    """Signal volume + avg engagement per platform (chart data)."""
    rows = db.execute(
        select(
            FashionSignal.platform,
            func.count(FashionSignal.id),
            func.avg(FashionSignal.engagement_score),
        ).group_by(FashionSignal.platform)
    ).all()
    return [
        {"platform": p, "signals": n, "avg_engagement": round(float(e or 0), 3)}
        for p, n, e in rows
    ]


@router.get("/velocity")
def trend_velocity(
    days: int = Query(14, ge=1, le=90),
    db: Session = Depends(get_db),
):
    """Daily signal counts over time (trend velocity chart)."""
    since = utcnow() - timedelta(days=days)
    rows = db.execute(
        select(FashionSignal.timestamp, FashionSignal.engagement_score).where(
            FashionSignal.timestamp >= since
        )
    ).all()
    buckets: dict[str, dict] = {}
    for ts, eng in rows:
        day = ts.date().isoformat()
        b = buckets.setdefault(day, {"date": day, "signals": 0, "engagement": 0.0})
        b["signals"] += 1
        b["engagement"] += float(eng or 0)
    return sorted(buckets.values(), key=lambda x: x["date"])
