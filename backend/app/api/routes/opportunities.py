"""Opportunity endpoints — the ranked top-50 board."""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Opportunity
from app.schemas import OpportunityOut

router = APIRouter()


@router.get("", response_model=list[OpportunityOut])
def list_opportunities(
    category: str | None = None,
    aesthetic: str | None = None,
    stage: str | None = Query(None, description="early/rising/peak/declining"),
    limit: int = Query(50, ge=1, le=200),
    db: Session = Depends(get_db),
):
    stmt = select(Opportunity)
    if category:
        stmt = stmt.where(Opportunity.category == category)
    if aesthetic:
        stmt = stmt.where(Opportunity.aesthetic == aesthetic)
    if stage:
        stmt = stmt.where(Opportunity.trend_stage == stage)
    stmt = stmt.order_by(Opportunity.opportunity_score.desc()).limit(limit)
    return db.scalars(stmt).all()


@router.get("/{opportunity_id}", response_model=OpportunityOut)
def get_opportunity(opportunity_id: str, db: Session = Depends(get_db)):
    opp = db.get(Opportunity, opportunity_id)
    if not opp:
        raise HTTPException(404, "opportunity not found")
    return opp
