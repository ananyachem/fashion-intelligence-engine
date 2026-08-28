"""Phase 1 ingestion: run collectors and persist raw signals."""

from __future__ import annotations

from sqlalchemy.orm import Session

from app.collectors import all_collectors, get_collector
from app.models import CollectorRun, RawSignal
from app.utils.logging import get_logger

log = get_logger("pipeline.collect")


def collect_signals(db: Session, platform: str | None = None) -> int:
    """Run collectors (all, or one platform) and store raw signals.

    Records a CollectorRun health row per collector (live vs fallback, errors,
    latency) so the system is auditable in production. Returns rows inserted.
    """
    collectors = [get_collector(platform)] if platform else all_collectors()
    collectors = [c for c in collectors if c is not None]

    inserted = 0
    for collector in collectors:
        signals = collector.run()
        for raw in signals:
            db.add(
                RawSignal(
                    platform=raw["platform"],
                    signal_text=raw["signal_text"],
                    signal_type=raw["signal_type"],
                    timestamp=raw["timestamp"],
                    url=raw.get("url"),
                    engagement_metrics=raw.get("engagement_metrics", {}),
                    signal_metadata=raw.get("metadata", {}),
                )
            )
            inserted += 1

        r = collector.last_run or {}
        db.add(
            CollectorRun(
                platform=r.get("platform", collector.platform),
                provenance=r.get("provenance", "unknown"),
                live=bool(r.get("live", False)),
                count=int(r.get("count", len(signals))),
                ok=bool(r.get("ok", True)),
                error=r.get("error"),
                duration_ms=float(r.get("duration_ms", 0.0)),
            )
        )

    db.commit()
    log.info("ingested %d raw signals across %d collectors", inserted, len(collectors))
    return inserted
