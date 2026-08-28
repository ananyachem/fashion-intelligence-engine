"""Phase 3: extract structured fashion attributes from signal text.

Uses OpenAI when configured; otherwise a deterministic heuristic extractor
built on the controlled vocabularies in ``app.utils.text``.
"""

from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.ai import get_ai_client
from app.ai.client import AINotAvailable
from app.models import AIAttributes, FashionSignal
from app.pipeline.demographics import age_bracket_from_text, gender_from_text
from app.utils.logging import get_logger
from app.utils.text import (
    category_for_product,
    extract_aesthetics,
    extract_colors,
    extract_fabrics,
    extract_patterns,
    extract_product_types,
    STYLE_DESCRIPTORS,
    _find_terms,  # reuse internal matcher
)

log = get_logger("pipeline.extract")

ATTRIBUTE_FIELDS = [
    "product_type",
    "primary_color",
    "secondary_color",
    "fabric",
    "pattern",
    "fit",
    "silhouette",
    "neckline",
    "sleeve_length",
    "garment_length",
    "style",
    "aesthetic",
    "season",
    "occasion",
    "target_gender",
]

_SYSTEM_PROMPT = (
    "You are a fashion attribute extraction engine. Given a short fashion "
    "signal (a caption, headline, search term, or product title), extract "
    "structured apparel attributes. Respond ONLY with a JSON object containing "
    "these keys: product_type, primary_color, secondary_color, fabric, pattern, "
    "fit, silhouette, neckline, sleeve_length, garment_length, style, aesthetic, "
    "season, occasion, target_gender, confidence_score (0..1). Use null for "
    "unknown fields. Keep values lowercase and concise."
)


def _heuristic(text: str) -> dict:
    colors = extract_colors(text)
    fabrics = extract_fabrics(text)
    patterns = extract_patterns(text)
    aesthetics = extract_aesthetics(text)
    products = extract_product_types(text)
    fits = _find_terms(text, STYLE_DESCRIPTORS)

    low = text.lower()
    season = None
    for s in ("summer", "winter", "spring", "fall", "autumn"):
        if s in low:
            season = "fall" if s == "autumn" else s
            break

    aesthetic = aesthetics[0] if aesthetics else None
    target_gender = gender_from_text(text, aesthetic)
    target_age = age_bracket_from_text(text, aesthetic)

    matched = len(colors) + len(fabrics) + len(products) + len(aesthetics)
    confidence = min(0.95, 0.35 + 0.12 * matched)

    return {
        "target_age": target_age,
        "product_type": products[0] if products else None,
        "primary_color": colors[0] if colors else None,
        "secondary_color": colors[1] if len(colors) > 1 else None,
        "fabric": fabrics[0] if fabrics else None,
        "pattern": patterns[0] if patterns else None,
        "fit": fits[0] if fits else None,
        "silhouette": None,
        "neckline": None,
        "sleeve_length": None,
        "garment_length": None,
        "style": fits[0] if fits else (aesthetics[0] if aesthetics else None),
        "aesthetic": aesthetics[0] if aesthetics else None,
        "season": season,
        "occasion": None,
        "target_gender": target_gender,
        "confidence_score": round(confidence, 2),
        "source": "heuristic",
    }


def _via_openai(text: str) -> dict | None:
    client = get_ai_client()
    try:
        data = client.complete_json(_SYSTEM_PROMPT, f"Signal: {text}")
    except AINotAvailable:
        return None
    out = {f: data.get(f) for f in ATTRIBUTE_FIELDS}
    out["confidence_score"] = float(data.get("confidence_score", 0.7) or 0.7)
    out["source"] = "openai"
    return out


def extract_attributes(db: Session, limit: int | None = None) -> int:
    """Extract attributes for signals that don't have them yet. Returns count."""
    stmt = (
        select(FashionSignal).outerjoin(AIAttributes).where(AIAttributes.id.is_(None))
    )
    if limit:
        stmt = stmt.limit(limit)
    signals = db.scalars(stmt).all()

    processed = 0
    for sig in signals:
        attrs = _via_openai(sig.text) or _heuristic(sig.text)
        category = category_for_product(attrs.get("product_type"))
        if category != "unknown" and sig.category == "unknown":
            sig.category = category
        db.add(
            AIAttributes(
                fashion_signal_id=sig.id,
                confidence_score=attrs.pop("confidence_score", 0.0),
                source=attrs.pop("source", "heuristic"),
                raw=attrs.copy(),
                **{k: attrs.get(k) for k in ATTRIBUTE_FIELDS},
            )
        )
        processed += 1

    db.commit()
    log.info("extracted attributes for %d signals", processed)
    return processed
