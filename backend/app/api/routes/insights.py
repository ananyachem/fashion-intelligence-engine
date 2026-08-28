"""Insight endpoints for regional, demographic and time-series trend analytics."""

from __future__ import annotations

from datetime import timedelta

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import AIAttributes, FashionSignal, Opportunity, Product, TrendScore
from app.models.base import utcnow
from app.pipeline.demographics import (
    age_distribution,
    demographic_for,
    gender_distribution,
    platform_weights,
)
from app.schemas import (
    DailyDropOut,
    DemographicBreakdownOut,
    GenderInsightOut,
    RegionInsightOut,
    TimeSeriesPointOut,
)

router = APIRouter()


@router.get("/regions", response_model=list[RegionInsightOut])
def region_insights(
    limit: int = Query(10, ge=1, le=50),
    db: Session = Depends(get_db),
):
    """Signal volume and engagement by region."""
    rows = db.execute(
        select(
            FashionSignal.region,
            func.count(FashionSignal.id),
            func.avg(FashionSignal.engagement_score),
        )
        .group_by(FashionSignal.region)
        .order_by(func.count(FashionSignal.id).desc())
        .limit(limit)
    ).all()

    return [
        {
            "region": region or "global",
            "signals": int(count or 0),
            "avg_engagement": round(float(avg or 0), 3),
        }
        for region, count, avg in rows
    ]


@router.get("/genders", response_model=list[GenderInsightOut])
def gender_insights(
    limit: int = Query(10, ge=1, le=50),
    db: Session = Depends(get_db),
):
    """Inferred target audience and engagement by gender audience."""
    rows = db.execute(
        select(
            func.coalesce(AIAttributes.target_gender, "unknown"),
            func.count(FashionSignal.id),
            func.avg(FashionSignal.engagement_score),
        )
        .join(FashionSignal, FashionSignal.id == AIAttributes.fashion_signal_id)
        .group_by(func.coalesce(AIAttributes.target_gender, "unknown"))
        .order_by(func.count(FashionSignal.id).desc())
        .limit(limit)
    ).all()

    return [
        {
            "target_gender": gender or "unknown",
            "signals": int(count or 0),
            "avg_engagement": round(float(avg or 0), 3),
        }
        for gender, count, avg in rows
    ]


@router.get("/time-series", response_model=list[TimeSeriesPointOut])
def time_series_insights(
    days: int = Query(90, ge=7, le=365),
    group_by: str = Query("day", description="day/week/month/year"),
    db: Session = Depends(get_db),
):
    """Aggregate signal volume and engagement over time."""
    group_by = group_by.lower()
    formats = {
        "day": "%Y-%m-%d",
        "week": "%Y-%W",
        "month": "%Y-%m",
        "year": "%Y",
    }
    period_format = formats.get(group_by)
    if period_format is None:
        period_format = formats["day"]

    since = utcnow() - timedelta(days=days)
    period = func.strftime(period_format, FashionSignal.timestamp)
    rows = db.execute(
        select(
            period.label("period"),
            func.count(FashionSignal.id),
            func.avg(FashionSignal.engagement_score),
        )
        .where(FashionSignal.timestamp >= since)
        .group_by(period)
        .order_by(period)
    ).all()

    return [
        {
            "period": period,
            "signals": int(count or 0),
            "avg_engagement": round(float(avg or 0), 3),
        }
        for period, count, avg in rows
    ]


_PERIOD_FORMATS = {"day": "%Y-%m-%d", "week": "%Y-W%W", "month": "%Y-%m", "year": "%Y"}


@router.get("/trend-timeline", response_model=list[TimeSeriesPointOut])
def trend_timeline(
    label: str = Query(
        ..., description="Concept to track, e.g. 'coquette' or 'butter yellow'"
    ),
    days: int = Query(365, ge=7, le=730),
    group_by: str = Query("week", description="day/week/month/year"),
    db: Session = Depends(get_db),
):
    """Daily/weekly/monthly/yearly signal volume for ONE trend/concept."""
    period_format = _PERIOD_FORMATS.get(group_by.lower(), _PERIOD_FORMATS["week"])
    since = utcnow() - timedelta(days=days)
    like = f"%{label.lower()}%"
    period = func.strftime(period_format, FashionSignal.timestamp)

    rows = db.execute(
        select(
            period.label("period"),
            func.count(func.distinct(FashionSignal.id)),
            func.avg(FashionSignal.engagement_score),
        )
        .outerjoin(AIAttributes, AIAttributes.fashion_signal_id == FashionSignal.id)
        .where(FashionSignal.timestamp >= since)
        .where(
            func.lower(FashionSignal.text).like(like)
            | (func.lower(AIAttributes.aesthetic) == label.lower())
            | (func.lower(AIAttributes.primary_color) == label.lower())
            | (func.lower(AIAttributes.product_type) == label.lower())
            | (func.lower(AIAttributes.fabric) == label.lower())
        )
        .group_by(period)
        .order_by(period)
    ).all()

    return [
        {"period": p, "signals": int(c or 0), "avg_engagement": round(float(a or 0), 3)}
        for p, c, a in rows
    ]


@router.get("/demographics", response_model=DemographicBreakdownOut)
def demographic_breakdown(db: Session = Depends(get_db)):
    """Which demographics to target, weighted by current aesthetic trend strength."""
    rows = db.execute(
        select(TrendScore.label, TrendScore.trend_score, TrendScore.trend_stage)
        .where(TrendScore.level == "aesthetic")
        .order_by(TrendScore.trend_score.desc())
    ).all()

    age_w: dict[str, float] = {}
    gender_w: dict[str, float] = {}
    platform_w: dict[str, float] = {}
    segments: list[dict] = []

    for label, score, stage in rows:
        weight = float(score or 0) or 0.01
        demo = demographic_for(label)
        age_w[demo["age_bracket"]] = age_w.get(demo["age_bracket"], 0) + weight
        for g, share in demo["gender_split"].items():
            gender_w[g] = gender_w.get(g, 0) + weight * share
        for plat in demo["platforms"]:
            platform_w[plat] = platform_w.get(plat, 0) + weight
        segments.append(
            {
                "aesthetic": label,
                "trend_score": round(weight, 4),
                "trend_stage": stage or "early",
                "age_range": demo["age_range"],
                "age_bracket": demo["age_bracket"],
                "gender": demo["gender"],
                "spend": demo["spend"],
                "platforms": demo["platforms"],
                "region_skew": demo["region_skew"],
                "summary": demo["summary"],
                "by_age": age_distribution(demo["age_bracket"]),
                "by_gender": gender_distribution(demo),
                "by_platform": platform_weights(demo["platforms"]),
            }
        )

    def _normalize(d: dict[str, float], key: str) -> list[dict]:
        total = sum(d.values()) or 1.0
        return sorted(
            ({key: k, "weight_pct": round(100 * v / total, 1)} for k, v in d.items()),
            key=lambda x: x["weight_pct"],
            reverse=True,
        )

    return {
        "by_age": _normalize(age_w, "bracket"),
        "by_gender": _normalize(gender_w, "gender"),
        "by_platform": _normalize(platform_w, "platform"),
        "segments": segments[:12],
    }


@router.get("/daily-drop", response_model=list[DailyDropOut])
def daily_drop(
    limit: int = Query(5, ge=1, le=20),
    db: Session = Depends(get_db),
):
    """Today's recommended designs to generate, ranked by opportunity score."""
    rows = db.execute(
        select(Product, Opportunity)
        .join(Opportunity, Product.opportunity_id == Opportunity.id)
        .order_by(Opportunity.opportunity_score.desc())
        .limit(limit)
    ).all()

    out = []
    for product, opp in rows:
        spec = product.design_spec or {}
        econ = spec.get("pod_economics", {})
        demo = spec.get("demographic") or demographic_for(opp.aesthetic)
        out.append(
            {
                "product_id": product.id,
                "opportunity_id": opp.id,
                "name": product.name,
                "title": opp.title,
                "aesthetic": opp.aesthetic,
                "primary_color": opp.primary_color,
                "category": opp.category,
                "trend_stage": opp.trend_stage,
                "opportunity_score": opp.opportunity_score,
                "estimated_time_to_peak_weeks": opp.estimated_time_to_peak_weeks,
                "blank_product": spec.get("blank_product"),
                "print_method": spec.get("print_method"),
                "print_placement": spec.get("print_placement"),
                "art_prompt": spec.get("art_prompt"),
                "suggested_retail": econ.get("suggested_retail"),
                "profit_per_unit": econ.get("profit_per_unit"),
                "margin": econ.get("margin"),
                "demographic": demo,
                "shopify_description": product.shopify_description,
                "instagram_caption": product.instagram_caption,
                "tiktok_hook": product.tiktok_hook,
            }
        )
    return out
