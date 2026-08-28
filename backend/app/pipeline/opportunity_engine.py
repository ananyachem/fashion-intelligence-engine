"""Phase 6: turn trends into ranked business opportunities.

BEST OPPORTUNITY = HIGH GROWTH + LOW COMPETITION + EARLY STAGE.
Opportunities are built primarily from *cluster* trends (the differentiator),
enriched with the knowledge graph's strongest neighbors for missing attributes.
"""

from __future__ import annotations

import statistics
from collections import defaultdict

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.models import (
    AIAttributes,
    FashionSignal,
    KnowledgeGraphNode,
    Opportunity,
    TrendScore,
    TrendValidation,
)
from app.pipeline.demographics import audience_sentence, demographic_for
from app.pipeline.knowledge_graph import neighbors
from app.utils.logging import get_logger
from app.utils.text import category_for_product

log = get_logger("pipeline.opportunity")

# Fallback retail price bands (USD) by category.
PRICE_BANDS = {
    "top": (18, 38),
    "bottom": (24, 52),
    "dress": (32, 72),
    "outerwear": (48, 120),
    "footwear": (30, 78),
    "accessory": (22, 58),
    "set": (38, 84),
    "unknown": (20, 60),
}

STAGE_TIME_TO_PEAK = {"early": 6, "rising": 3, "peak": 1, "declining": 0}
STAGE_BONUS = {"early": 1.0, "rising": 0.7, "peak": 0.3, "declining": 0.05}


def _price_map(db: Session) -> dict[str, tuple[float, float]]:
    """Median observed marketplace price per category, when available."""
    prices: dict[str, list[float]] = defaultdict(list)
    rows = db.scalars(
        select(FashionSignal).where(
            FashionSignal.platform.in_(["amazon", "aliexpress"])
        )
    ).all()
    for sig in rows:
        price = (sig.raw_metadata or {}).get("price")
        if isinstance(price, (int, float)) and price > 0:
            prices[sig.category].append(float(price))
    out: dict[str, tuple[float, float]] = {}
    for cat, vals in prices.items():
        if len(vals) >= 2:
            med = statistics.median(vals)
            out[cat] = (round(med * 1.4, 2), round(med * 2.6, 2))  # retail markup band
    return out


def _enrich_from_graph(db: Session, components: dict) -> dict:
    """Use the knowledge graph to fill in a recommended fabric/color if missing."""
    seed_name = components.get("aesthetic") or components.get("product_type")
    if not seed_name:
        return components
    node = db.scalar(
        select(KnowledgeGraphNode).where(KnowledgeGraphNode.name == seed_name)
    )
    if not node:
        return components
    for nb in neighbors(db, node.id, limit=20):
        if nb["node_type"] == "fabric" and "fabric" not in components:
            components["fabric"] = nb["name"]
        if nb["node_type"] == "color" and "color" not in components:
            components["color"] = nb["name"]
    return components


def _title(components: dict) -> str:
    order = ["color", "fabric", "aesthetic", "product_type"]
    seen = [components[k] for k in order if components.get(k)]
    # avoid "coquette ... dress" reading oddly: aesthetic before product, color first
    parts = []
    for k in ["color", "fabric", "product_type"]:
        if components.get(k):
            parts.append(components[k])
    label = " ".join(parts).title()
    aesthetic = components.get("aesthetic")
    if aesthetic and aesthetic not in label.lower():
        label = f"{label} ({aesthetic.title()})"
    return label or " ".join(seen).title() or "Fashion Opportunity"


def generate_opportunities(db: Session, top_n: int = 50) -> int:
    price_overrides = _price_map(db)

    # Pull cluster trends + strong single-node product/aesthetic trends.
    clusters = db.scalars(
        select(TrendScore)
        .where(TrendScore.level == "cluster")
        .order_by(TrendScore.trend_score.desc())
    ).all()
    products = db.scalars(
        select(TrendScore)
        .where(TrendScore.level == "product")
        .order_by(TrendScore.trend_score.desc())
        .limit(15)
    ).all()

    # Validation verdicts gate which trends are allowed to become opportunities.
    validations = {
        (v.level, v.label): v for v in db.scalars(select(TrendValidation)).all()
    }

    db.execute(delete(Opportunity))
    db.flush()

    candidates: list[TrendScore] = list(clusters) + list(products)
    written = 0
    skipped_noise = 0
    seen_titles: set[str] = set()
    for ts in candidates:
        # Never surface unvalidated noise as a business opportunity.
        val = validations.get((ts.level, ts.label))
        if val and val.status == "noise":
            skipped_noise += 1
            continue

        components = _parse_components(ts)
        components = _enrich_from_graph(db, components)
        product_type = components.get("product_type")
        category = category_for_product(product_type) if product_type else "unknown"

        title = _title(components)
        title_key = title.lower()
        if title_key in seen_titles:
            continue
        seen_titles.add(title_key)

        demand = ts.trend_score
        competition = round(1.0 - ts.inverse_competition_density, 4)
        stage_bonus = STAGE_BONUS.get(ts.trend_stage, 0.3)
        # Validation acts as a multiplier: validated trends keep full score,
        # emerging are lightly discounted, unconfirmed are heavily discounted.
        val_factor = {"validated": 1.0, "emerging": 0.85, "unconfirmed": 0.55}.get(
            val.status if val else "emerging", 0.85
        )
        opp_score = round(
            (0.45 * demand + 0.30 * (1 - competition) + 0.25 * stage_bonus)
            * val_factor,
            4,
        )
        base_conf = 0.4 + 0.5 * ts.mention_frequency + 0.1 * ts.cross_platform_presence
        if val:
            base_conf = 0.5 * base_conf + 0.5 * val.confidence
        confidence = round(min(0.95, base_conf), 2)

        lo, hi = price_overrides.get(
            category, PRICE_BANDS.get(category, PRICE_BANDS["unknown"])
        )

        if val:
            components = {
                **components,
                "_validation": {
                    "status": val.status,
                    "confidence": val.confidence,
                    "corroborating_platforms": val.corroborating_platforms,
                    "live_platforms": val.live_platforms,
                    "live_ratio": val.live_ratio,
                    "supporting_signals": val.supporting_signals,
                    "reasons": val.reasons,
                },
            }

        db.add(
            Opportunity(
                title=title,
                product_type=product_type,
                category=category,
                aesthetic=components.get("aesthetic"),
                primary_color=components.get("color"),
                fabric=components.get("fabric"),
                target_audience=_audience(components),
                price_min=lo,
                price_max=hi,
                demand_score=round(demand, 4),
                competition_score=competition,
                trend_stage=ts.trend_stage,
                estimated_time_to_peak_weeks=STAGE_TIME_TO_PEAK.get(ts.trend_stage, 4),
                confidence_score=confidence,
                opportunity_score=opp_score,
                components=components,
                rationale=_rationale(ts, competition),
            )
        )
        written += 1

    db.commit()

    # Keep only the top N by opportunity_score.
    keep = db.scalars(
        select(Opportunity.id)
        .order_by(Opportunity.opportunity_score.desc())
        .limit(top_n)
    ).all()
    if written > top_n:
        db.execute(delete(Opportunity).where(Opportunity.id.notin_(keep)))
        db.commit()

    final = min(written, top_n)
    log.info(
        "generated %d opportunities (kept top %d, skipped %d noise)",
        written,
        final,
        skipped_noise,
    )
    return final


def _parse_components(ts: TrendScore) -> dict:
    if ts.level == "cluster":
        comp: dict = {}
        # label like "coquette + dress + butter yellow" — classify each token
        for token in [t.strip() for t in ts.label.split("+")]:
            from app.utils.text import (
                AESTHETICS,
                COLORS,
                FABRICS,
                PRODUCT_CATEGORY,
            )

            if token in AESTHETICS:
                comp["aesthetic"] = token
            elif token in COLORS:
                comp["color"] = token
            elif token in FABRICS:
                comp["fabric"] = token
            elif token in PRODUCT_CATEGORY:
                comp["product_type"] = token
            else:
                comp.setdefault("product_type", token)
        return comp
    if ts.level == "product":
        return {"product_type": ts.label}
    return {ts.level: ts.label}


def _audience(components: dict) -> str:
    return audience_sentence(components.get("aesthetic"))


def _rationale(ts: TrendScore, competition: float) -> str:
    return (
        f"{ts.trend_stage.title()}-stage trend with growth {ts.growth_rate:.2f}, "
        f"engagement velocity {ts.engagement_velocity:.2f}, cross-platform "
        f"presence {ts.cross_platform_presence:.2f}, competition {competition:.2f}."
    )
