"""Phase 1 ingestion: run collectors and persist raw signals."""
from __future__ import annotations

from sqlalchemy.orm import Session

from app.collectors import all_collectors, get_collector
from app.models import RawSignal
from app.utils.logging import get_logger

log = get_logger("pipeline.collect")


def collect_signals(db: Session, platform: str | None = None) -> int:
    """Run collectors (all, or one platform) and store raw signals.

    Returns the number of raw signals inserted.
    """
    collectors = [get_collector(platform)] if platform else all_collectors()
    collectors = [c for c in collectors if c is not None]

    inserted = 0
    for collector in collectors:
        for raw in collector.run():
            db.add(RawSignal(
                platform=raw["platform"],
                signal_text=raw["signal_text"],
                signal_type=raw["signal_type"],
                timestamp=raw["timestamp"],
                url=raw.get("url"),
                engagement_metrics=raw.get("engagement_metrics", {}),
                signal_metadata=raw.get("metadata", {}),
            ))
            inserted += 1
    db.commit()
    log.info("ingested %d raw signals", inserted)
    return inserted
