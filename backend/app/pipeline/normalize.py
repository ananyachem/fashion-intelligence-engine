"""Phase 2: normalize raw signals into unified, deduped FashionSignals."""

from __future__ import annotations

import math

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import FashionSignal, RawSignal
from app.utils.logging import get_logger
from app.utils.text import (
    category_for_product,
    clean_text,
    content_hash,
    extract_keywords,
    extract_product_types,
)

log = get_logger("pipeline.normalize")

# Weight each engagement metric so heterogeneous platforms become comparable.
ENGAGEMENT_WEIGHTS = {
    "views": 0.05,
    "impressions": 0.02,
    "likes": 1.0,
    "saves": 1.5,
    "upvotes": 1.2,
    "comments": 2.0,
    "shares": 3.0,
    "orders": 2.0,
    "reviews": 1.5,
    "search_volume": 2.0,
    "growth": 1.0,
}


def _engagement_score(metrics: dict) -> float:
    """Log-scaled weighted engagement so a 2M-view post doesn't dwarf everything."""
    weighted = 0.0
    for key, value in (metrics or {}).items():
        try:
            weighted += ENGAGEMENT_WEIGHTS.get(key, 0.3) * float(value)
        except (TypeError, ValueError):
            continue
    return round(math.log1p(max(weighted, 0.0)), 4)


def _category(raw: RawSignal, text: str) -> str:
    meta_cat = (raw.signal_metadata or {}).get("category")
    if meta_cat:
        # Map marketplace category strings to our taxonomy where possible.
        mapped = category_for_product(meta_cat)
        if mapped != "unknown":
            return mapped
        if meta_cat in {"top", "bottom", "dress", "outerwear", "footwear", "accessory"}:
            return meta_cat
    pts = extract_product_types(text)
    if pts:
        return category_for_product(pts[0])
    return "unknown"


def normalize_signals(db: Session) -> int:
    """Convert all unprocessed raw signals into FashionSignals. Returns count."""
    raws = db.scalars(select(RawSignal).where(RawSignal.processed.is_(False))).all()

    # Track hashes already present to dedupe (existing + within this batch).
    existing_hashes = set(db.scalars(select(FashionSignal.content_hash)).all())
    created = 0

    for raw in raws:
        text = clean_text(raw.signal_text)
        chash = content_hash(text)
        raw.processed = True
        if not text or chash in existing_hashes:
            continue
        existing_hashes.add(chash)

        region = (raw.signal_metadata or {}).get("region", "global")
        db.add(
            FashionSignal(
                raw_signal_id=raw.id,
                platform=raw.platform,
                text=text,
                category=_category(raw, text),
                keywords=extract_keywords(text),
                timestamp=raw.timestamp,
                source_url=raw.url,
                engagement_score=_engagement_score(raw.engagement_metrics),
                region=region,
                raw_metadata=raw.signal_metadata or {},
                content_hash=chash,
            )
        )
        created += 1

    db.commit()
    log.info("normalized %d signals (from %d raw)", created, len(raws))
    return created
