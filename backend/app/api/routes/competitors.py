"""Competitor intelligence endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Competitor
from app.schemas import CompetitorOut

router = APIRouter()


@router.get("", response_model=list[CompetitorOut])
def list_competitors(db: Session = Depends(get_db)):
    return db.scalars(
        select(Competitor).order_by(Competitor.saturation_score.desc())
    ).all()
