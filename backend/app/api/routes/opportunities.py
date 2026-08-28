"""Opportunity endpoints — the ranked top-50 board."""

from __future__ import annotations

import re
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.database import get_db
from app.models import (
    AIAttributes,
    FashionSignal,
    Opportunity,
    OpportunityDecision,
    Product,
)
from app.pipeline.product_generator import create_product_for_opportunity
from app.schemas import (
    OpportunityDecisionIn,
    OpportunityEvidenceOut,
    OpportunityOut,
    ProductOut,
)
from app.utils.logging import get_logger

router = APIRouter()
log = get_logger("api.opportunities")


@router.get("", response_model=list[OpportunityOut])
def list_opportunities(
    category: str | None = None,
    aesthetic: str | None = None,
    stage: Literal["early", "rising", "peak", "declining"] | None = Query(
        None, description="early/rising/peak/declining"
    ),
    limit: int = Query(50, ge=1, le=200),
    db: Session = Depends(get_db),
):
    stmt = select(Opportunity).options(selectinload(Opportunity.decision))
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
    opp = db.scalar(
        select(Opportunity)
        .where(Opportunity.id == opportunity_id)
        .options(selectinload(Opportunity.decision))
    )
    if not opp:
        raise HTTPException(404, "opportunity not found")
    return opp


@router.get("/{opportunity_id}/evidence", response_model=OpportunityEvidenceOut)
def get_opportunity_evidence(
    opportunity_id: str,
    limit: int = Query(12, ge=1, le=50),
    db: Session = Depends(get_db),
):
    opp = db.get(Opportunity, opportunity_id)
    if not opp:
        raise HTTPException(404, "opportunity not found")

    signals = _supporting_signals(db, opp, limit)
    validation = (opp.components or {}).get("_validation")
    limitations = _limitations(opp, validation, len(signals))
    return {
        "opportunity_id": opp.id,
        "title": opp.title,
        "validation": validation,
        "limitations": limitations,
        "signals": signals,
    }


@router.post("/{opportunity_id}/decision", response_model=OpportunityOut)
def set_decision(
    opportunity_id: str,
    payload: OpportunityDecisionIn,
    db: Session = Depends(get_db),
):
    opp = db.scalar(
        select(Opportunity)
        .where(Opportunity.id == opportunity_id)
        .options(selectinload(Opportunity.decision))
    )
    if not opp:
        raise HTTPException(404, "opportunity not found")

    decision = opp.decision or OpportunityDecision(opportunity_id=opp.id)
    decision.status = payload.status
    decision.notes = _clean_notes(payload.notes)
    db.add(decision)
    db.commit()
    db.refresh(opp)
    log.info(
        "opportunity decision updated",
        extra={"opportunity_id": opp.id, "status": payload.status},
    )
    return opp


@router.post("/{opportunity_id}/convert", response_model=ProductOut)
def convert_to_product_brief(opportunity_id: str, db: Session = Depends(get_db)):
    opp = db.scalar(
        select(Opportunity)
        .where(Opportunity.id == opportunity_id)
        .options(selectinload(Opportunity.decision))
    )
    if not opp:
        raise HTTPException(404, "opportunity not found")

    if opp.decision and opp.decision.converted_product_id:
        existing = db.get(Product, opp.decision.converted_product_id)
        if existing:
            return existing

    product = create_product_for_opportunity(db, opp)
    decision = opp.decision or OpportunityDecision(opportunity_id=opp.id)
    decision.status = "converted"
    decision.converted_product_id = product.id
    db.add(decision)
    db.commit()
    db.refresh(product)
    log.info(
        "opportunity converted to product",
        extra={"opportunity_id": opp.id, "product_id": product.id},
    )
    return product


def _clean_notes(notes: str | None) -> str | None:
    if notes is None:
        return None
    cleaned = notes.strip()
    if len(cleaned) > 1000:
        raise HTTPException(422, "notes must be 1000 characters or fewer")
    return cleaned or None


def _supporting_signals(db: Session, opp: Opportunity, limit: int) -> list[dict]:
    rows = db.execute(
        select(FashionSignal, AIAttributes)
        .join(AIAttributes, AIAttributes.fashion_signal_id == FashionSignal.id)
        .order_by(FashionSignal.engagement_score.desc(), FashionSignal.timestamp.desc())
    ).all()

    matched = []
    for sig, attr in rows:
        if _matches_opportunity(opp, sig, attr):
            matched.append(
                {
                    "id": sig.id,
                    "platform": sig.platform,
                    "text": sig.text,
                    "timestamp": sig.timestamp,
                    "engagement_score": sig.engagement_score,
                    "provenance": (sig.raw_metadata or {}).get(
                        "_provenance", "unknown"
                    ),
                    "source_url": sig.source_url,
                }
            )
        if len(matched) >= limit:
            break
    return matched


def _matches_opportunity(
    opp: Opportunity, sig: FashionSignal, attr: AIAttributes
) -> bool:
    checks = [
        (opp.aesthetic, attr.aesthetic),
        (opp.product_type, attr.product_type),
        (opp.primary_color, attr.primary_color),
        (opp.fabric, attr.fabric),
    ]
    for expected, actual in checks:
        if expected and actual and expected.lower() == actual.lower():
            return True
    return any(
        token and _contains_term(sig.text, token)
        for token in [opp.aesthetic, opp.product_type, opp.primary_color, opp.fabric]
    )


def _contains_term(text: str, term: str) -> bool:
    pattern = rf"(?<![a-z0-9]){re.escape(term.lower())}(?![a-z0-9])"
    return re.search(pattern, text.lower()) is not None


def _limitations(
    opp: Opportunity, validation: dict | None, signal_count: int
) -> list[str]:
    limitations: list[str] = []
    if not validation:
        limitations.append(
            "No validation verdict is attached; rerun the full pipeline to refresh evidence."
        )
    else:
        status = validation.get("status")
        if status in {"unconfirmed", "noise"}:
            limitations.append(
                f"Validation status is {status}; use as a research lead, not a launch decision."
            )
        if validation.get("live_ratio", 0) < 0.5:
            limitations.append(
                "Less than half of supporting signals are from confirmed live sources."
            )
        if validation.get("corroborating_platforms", 0) < 3:
            limitations.append("Trend has limited cross-platform corroboration.")
    if signal_count == 0:
        limitations.append(
            "No matching source signals were found for the current opportunity attributes."
        )
    if opp.competition_score > 0.7:
        limitations.append(
            "Competition score is high; validate creative differentiation before approving."
        )
    return limitations or [
        "Evidence is sufficient for operator review, but not a guarantee of sales performance."
    ]
