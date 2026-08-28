"""Signal browsing + search endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Depends, Query
from sqlalchemy import or_, select
from sqlalchemy.orm import Session, selectinload

from app.database import get_db
from app.models import FashionSignal
from app.schemas import SignalOut

router = APIRouter()


@router.get("", response_model=list[SignalOut])
def list_signals(
    q: str | None = Query(None, description="Full-text search over signal text"),
    platform: str | None = None,
    category: str | None = None,
    limit: int = Query(50, ge=1, le=500),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
):
    stmt = select(FashionSignal).options(selectinload(FashionSignal.attributes))
    if q:
        stmt = stmt.where(or_(FashionSignal.text.ilike(f"%{q}%")))
    if platform:
        stmt = stmt.where(FashionSignal.platform == platform)
    if category:
        stmt = stmt.where(FashionSignal.category == category)
    stmt = stmt.order_by(FashionSignal.timestamp.desc()).limit(limit).offset(offset)
    return db.scalars(stmt).all()
