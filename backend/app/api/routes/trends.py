"""Trend score endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import TrendScore
from app.schemas import TrendOut

router = APIRouter()


@router.get("", response_model=list[TrendOut])
def list_trends(
    level: str | None = Query(
        None, description="product/color/fabric/aesthetic/style/cluster"
    ),
    stage: str | None = Query(None, description="early/rising/peak/declining"),
    limit: int = Query(50, ge=1, le=300),
    db: Session = Depends(get_db),
):
    stmt = select(TrendScore)
    if level:
        stmt = stmt.where(TrendScore.level == level)
    if stage:
        stmt = stmt.where(TrendScore.trend_stage == stage)
    stmt = stmt.order_by(TrendScore.trend_score.desc()).limit(limit)
    return db.scalars(stmt).all()
