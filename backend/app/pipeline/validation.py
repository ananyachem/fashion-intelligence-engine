"""Phase 5b: validate trends against real, corroborated, live data.

A high trend_score alone is not trustworthy — it can be driven by one noisy
platform, a single-day spike, or bundled sample data. For companies to act on a
trend we attach an explicit, auditable verdict:

    validated   — corroborated across ≥3 platforms, mostly LIVE data, sustained
    emerging    — early but real: ≥2 platforms, some live data, enough volume
    unconfirmed — has volume but data is mostly fallback/sample (can't trust)
    noise       — too few signals or single-platform; ignore

Verdicts are deterministic and explain themselves (``reasons``).
"""

from __future__ import annotations

from collections import defaultdict
from datetime import timedelta
import re

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.models import AIAttributes, FashionSignal, TrendScore, TrendValidation
from app.models.base import utcnow
from app.utils.logging import get_logger

log = get_logger("pipeline.validation")

# Tunable thresholds — the knobs a customer would tune per risk appetite.
MIN_VOLUME = 3  # below this = noise
MIN_PLATFORMS_EMERGING = 2
MIN_PLATFORMS_VALIDATED = 3
MIN_VOLUME_VALIDATED = 5
MIN_LIVE_RATIO_VALIDATED = 0.5

LEVEL_FIELD = {
    "product": "product_type",
    "color": "primary_color",
    "fabric": "fabric",
    "aesthetic": "aesthetic",
    "style": "style",
}


def _provenance(sig: FashionSignal) -> str:
    return (sig.raw_metadata or {}).get("_provenance", "unknown")


def _matches(label: str, level: str, attr: AIAttributes, sig: FashionSignal) -> bool:
    """Does this signal support the given trend label?"""
    label = label.lower()
    if level == "cluster":
        # cluster label is "a + b + c" — require every component to be present.
        parts = [p.strip() for p in label.split("+")]
        haystack = " ".join(
            filter(
                None,
                [
                    (attr.aesthetic or "").lower(),
                    (attr.product_type or "").lower(),
                    (attr.primary_color or "").lower(),
                    (attr.secondary_color or "").lower(),
                    (attr.fabric or "").lower(),
                    sig.text.lower(),
                ],
            )
        )
        return all(part in haystack for part in parts)

    field = LEVEL_FIELD.get(level)
    if field:
        val = getattr(attr, field, None)
        if val and val.lower() == label:
            return True
    return _contains_term(sig.text, label)


def _contains_term(text: str, term: str) -> bool:
    pattern = rf"(?<![a-z0-9]){re.escape(term.lower())}(?![a-z0-9])"
    return re.search(pattern, text.lower()) is not None


def validate_trends(db: Session) -> int:
    """Compute and persist a validation verdict for every trend. Returns count."""
    rows = db.execute(
        select(FashionSignal, AIAttributes).join(
            AIAttributes, AIAttributes.fashion_signal_id == FashionSignal.id
        )
    ).all()
    trends = db.scalars(select(TrendScore)).all()

    now = utcnow()
    week = timedelta(days=7)

    db.execute(delete(TrendValidation))
    db.flush()

    written = 0
    for trend in trends:
        supporting = [
            (sig, attr)
            for sig, attr in rows
            if _matches(trend.label, trend.level, attr, sig)
        ]
        volume = len(supporting)
        platforms = {sig.platform for sig, _ in supporting}
        live_signals = [s for s, _ in supporting if _provenance(s) == "live"]
        live_platforms = {s.platform for s in live_signals}
        live_ratio = round(len(live_signals) / volume, 3) if volume else 0.0

        # sustained = appears across more than one calendar day (not a 1-shot spike)
        days = {_day(sig.timestamp, now) for sig, _ in supporting}
        sustained = len(days) >= 2

        status, confidence, reasons = _verdict(
            volume=volume,
            n_platforms=len(platforms),
            n_live_platforms=len(live_platforms),
            live_ratio=live_ratio,
            sustained=sustained,
            trend_score=trend.trend_score,
        )

        db.add(
            TrendValidation(
                level=trend.level,
                label=trend.label,
                status=status,
                confidence=confidence,
                corroborating_platforms=len(platforms),
                live_platforms=len(live_platforms),
                supporting_signals=volume,
                live_ratio=live_ratio,
                sustained=sustained,
                reasons=reasons,
                computed_at=now,
            )
        )
        written += 1

    db.commit()
    log.info("validated %d trends", written)
    return written


def _verdict(
    *,
    volume: int,
    n_platforms: int,
    n_live_platforms: int,
    live_ratio: float,
    sustained: bool,
    trend_score: float,
) -> tuple[str, float, list[str]]:
    reasons: list[str] = []

    if volume < MIN_VOLUME or n_platforms < 2:
        reasons.append(
            f"only {volume} signal(s) on {n_platforms} platform(s) — below noise floor"
        )
        return "noise", round(min(0.25, 0.05 * volume), 3), reasons

    # Validation core = cross-platform corroboration on LIVE data. Multi-day
    # persistence is a confidence booster, not a hard gate (day-one breadth is
    # still real validation).
    if (
        n_platforms >= MIN_PLATFORMS_VALIDATED
        and volume >= MIN_VOLUME_VALIDATED
        and live_ratio >= MIN_LIVE_RATIO_VALIDATED
    ):
        reasons.append(
            f"corroborated across {n_platforms} platforms ({n_live_platforms} live)"
        )
        reasons.append(f"{int(live_ratio * 100)}% of supporting signals are live")
        reasons.append(
            "sustained across multiple days"
            if sustained
            else "single-day breadth (watch for persistence)"
        )
        confidence = _confidence(
            volume, n_platforms, live_ratio, sustained, trend_score
        )
        return "validated", confidence, reasons

    if (
        n_platforms >= MIN_PLATFORMS_EMERGING
        and volume >= MIN_VOLUME
        and live_ratio > 0
    ):
        reasons.append(f"seen on {n_platforms} platforms ({n_live_platforms} live)")
        if not sustained:
            reasons.append("not yet sustained beyond a single day")
        if live_ratio < MIN_LIVE_RATIO_VALIDATED:
            reasons.append(f"only {int(live_ratio * 100)}% live data so far")
        confidence = (
            _confidence(volume, n_platforms, live_ratio, sustained, trend_score) * 0.7
        )
        return "emerging", round(confidence, 3), reasons

    reasons.append(
        f"{int(live_ratio * 100)}% live data — mostly fallback/sample, cannot confirm"
    )
    return "unconfirmed", round(0.2 + 0.2 * live_ratio, 3), reasons


def _confidence(volume, n_platforms, live_ratio, sustained, trend_score) -> float:
    vol_n = min(volume / 12.0, 1.0)
    plat_n = min(n_platforms / 5.0, 1.0)
    score = (
        0.30 * vol_n
        + 0.25 * plat_n
        + 0.25 * live_ratio
        + 0.10 * (1.0 if sustained else 0.0)
        + 0.10 * min(max(trend_score, 0.0), 1.0)
    )
    return round(min(score, 0.98), 3)


def _day(ts, ref):
    if ts.tzinfo is None:
        ts = ts.replace(tzinfo=ref.tzinfo)
    return ts.date().isoformat()
