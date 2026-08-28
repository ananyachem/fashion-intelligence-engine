"""Phase 5: compute trend velocity + scores per knowledge-graph node.

TrendScore = 0.30*engagement_velocity + 0.25*growth_rate
           + 0.20*search_interest + 0.15*cross_platform_presence
           + 0.10*inverse_competition_density

Every component is normalized to 0..1 before weighting. Scores are computed at
product / color / fabric / aesthetic / style level, plus a combined *cluster*
level built from the strongest co-occurring node pairs (the differentiator).
"""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass, field
from datetime import timedelta

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.models import AIAttributes, FashionSignal, KnowledgeGraphNode, TrendScore
from app.models.base import utcnow
from app.pipeline.knowledge_graph import _nodes_for
from app.utils.logging import get_logger

log = get_logger("pipeline.trend")

WEIGHTS = {
    "engagement_velocity": 0.30,
    "growth_rate": 0.25,
    "search_interest": 0.20,
    "cross_platform_presence": 0.15,
    "inverse_competition_density": 0.10,
}

SEARCH_PLATFORMS = {"google_trends", "pinterest"}
COMPETITION_PLATFORMS = {"amazon", "aliexpress"}

NODE_TYPE_TO_LEVEL = {
    "product_type": "product",
    "color": "color",
    "fabric": "fabric",
    "aesthetic": "aesthetic",
    "style": "style",
}


@dataclass
class NodeStats:
    mentions: int = 0
    recent: int = 0
    prev: int = 0
    engagement_recent: float = 0.0
    search_engagement: float = 0.0
    competition: int = 0
    platforms: set = field(default_factory=set)


def _squash_growth(recent: int, prev: int) -> float:
    raw = (recent - prev) / (prev + 1.0)
    # clamp [-1, 3] -> 0..1
    raw = max(-1.0, min(3.0, raw))
    return (raw + 1.0) / 4.0


def _stage(growth_norm: float, novelty: float, mentions: int, max_mentions: int) -> str:
    rel = mentions / (max_mentions or 1)
    if growth_norm < 0.2:
        return "declining"
    if rel < 0.35 and novelty > 0.5 and growth_norm > 0.3:
        return "early"
    if growth_norm > 0.55:
        return "rising"
    return "peak"


def compute_trends(db: Session) -> int:
    now = utcnow()
    window = timedelta(days=7)
    rows = db.execute(
        select(FashionSignal, AIAttributes).join(
            AIAttributes, AIAttributes.fashion_signal_id == FashionSignal.id
        )
    ).all()

    stats: dict[tuple[str, str], NodeStats] = defaultdict(NodeStats)
    for signal, attr in rows:
        age = now - _aware(signal.timestamp, now)
        for node in _nodes_for(attr):
            s = stats[node]
            s.mentions += 1
            s.platforms.add(signal.platform)
            if age <= window:
                s.recent += 1
                s.engagement_recent += signal.engagement_score
            elif age <= 2 * window:
                s.prev += 1
            if signal.platform in SEARCH_PLATFORMS:
                s.search_engagement += signal.engagement_score
            if signal.platform in COMPETITION_PLATFORMS:
                s.competition += 1

    if not stats:
        log.info("no signals to compute trends")
        return 0

    # node_id lookup for FK linkage
    node_ids = {
        (n.node_type, n.name): n.id
        for n in db.scalars(select(KnowledgeGraphNode)).all()
    }

    max_eng = max((s.engagement_recent for s in stats.values()), default=0) or 1.0
    max_search = max((s.search_engagement for s in stats.values()), default=0) or 1.0
    max_comp = max((s.competition for s in stats.values()), default=0) or 1.0
    max_mentions = max((s.mentions for s in stats.values()), default=0) or 1
    total_platforms = len({p for s in stats.values() for p in s.platforms}) or 1

    db.execute(delete(TrendScore))
    db.flush()

    written = 0
    for (ntype, name), s in stats.items():
        level = NODE_TYPE_TO_LEVEL.get(ntype)
        if level is None:
            continue
        engagement_velocity = s.engagement_recent / max_eng
        growth_rate = _squash_growth(s.recent, s.prev)
        search_interest = s.search_engagement / max_search
        cross_platform = len(s.platforms) / total_platforms
        inv_competition = 1.0 - (s.competition / max_comp)
        novelty = s.recent / (s.mentions or 1)

        score = sum(
            WEIGHTS[k] * v
            for k, v in {
                "engagement_velocity": engagement_velocity,
                "growth_rate": growth_rate,
                "search_interest": search_interest,
                "cross_platform_presence": cross_platform,
                "inverse_competition_density": inv_competition,
            }.items()
        )

        db.add(
            TrendScore(
                node_id=node_ids.get((ntype, name)),
                level=level,
                label=name,
                mention_frequency=round(s.mentions / max_mentions, 4),
                growth_rate=round(growth_rate, 4),
                engagement_velocity=round(engagement_velocity, 4),
                search_interest=round(search_interest, 4),
                cross_platform_presence=round(cross_platform, 4),
                inverse_competition_density=round(inv_competition, 4),
                novelty_score=round(novelty, 4),
                trend_score=round(score, 4),
                trend_stage=_stage(growth_rate, novelty, s.mentions, max_mentions),
                computed_at=now,
            )
        )
        written += 1

    written += _compute_clusters(
        db, rows, stats, now, max_eng, max_mentions, total_platforms
    )
    db.commit()
    log.info("computed %d trend scores", written)
    return written


def _compute_clusters(
    db, rows, stats, now, max_eng, max_mentions, total_platforms
) -> int:
    """Combined cluster trends — co-occurring (aesthetic, product, color) triples."""
    window = timedelta(days=7)
    cluster_stats: dict[str, NodeStats] = defaultdict(NodeStats)
    cluster_components: dict[str, dict] = {}

    for signal, attr in rows:
        parts = []
        if attr.aesthetic:
            parts.append(("aesthetic", attr.aesthetic.lower()))
        if attr.product_type:
            parts.append(("product_type", attr.product_type.lower()))
        if attr.primary_color:
            parts.append(("color", attr.primary_color.lower()))
        if len(parts) < 2:
            continue
        label = " + ".join(p[1] for p in parts)
        s = cluster_stats[label]
        s.mentions += 1
        s.platforms.add(signal.platform)
        age = now - _aware(signal.timestamp, now)
        if age <= window:
            s.recent += 1
            s.engagement_recent += signal.engagement_score
        elif age <= 2 * window:
            s.prev += 1
        if signal.platform in COMPETITION_PLATFORMS:
            s.competition += 1
        cluster_components[label] = {k: v for k, v in parts}

    written = 0
    max_comp = max((s.competition for s in cluster_stats.values()), default=0) or 1.0
    for label, s in cluster_stats.items():
        if s.mentions < 2:
            continue
        engagement_velocity = s.engagement_recent / max_eng
        growth_rate = _squash_growth(s.recent, s.prev)
        cross_platform = len(s.platforms) / total_platforms
        inv_competition = 1.0 - (s.competition / max_comp)
        novelty = s.recent / (s.mentions or 1)
        score = (
            0.30 * engagement_velocity
            + 0.25 * growth_rate
            + 0.20 * cross_platform
            + 0.15 * cross_platform
            + 0.10 * inv_competition
        )
        db.add(
            TrendScore(
                node_id=None,
                level="cluster",
                label=label,
                mention_frequency=round(s.mentions / max_mentions, 4),
                growth_rate=round(growth_rate, 4),
                engagement_velocity=round(engagement_velocity, 4),
                search_interest=0.0,
                cross_platform_presence=round(cross_platform, 4),
                inverse_competition_density=round(inv_competition, 4),
                novelty_score=round(novelty, 4),
                trend_score=round(score, 4),
                trend_stage=_stage(growth_rate, novelty, s.mentions, max_mentions),
                computed_at=now,
            )
        )
        written += 1
    return written


def _aware(dt, ref):
    """Make naive DB timestamps tz-aware to match utcnow()."""
    if dt.tzinfo is None:
        return dt.replace(tzinfo=ref.tzinfo)
    return dt
