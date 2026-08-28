"""Production observability + trend-validation tables.

These are append/replace artifacts that make the engine auditable:
  * CollectorRun  — per-collector health for each ingestion run (live vs fallback)
  * TrendValidation — a verdict on whether each trend is corroborated by real data
"""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import JSON, Boolean, DateTime, Float, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base
from app.models.base import gen_uuid, utcnow


class CollectorRun(Base):
    __tablename__ = "collector_runs"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=gen_uuid)
    platform: Mapped[str] = mapped_column(String(50), index=True)
    provenance: Mapped[str] = mapped_column(String(20))  # live/fallback/sample
    live: Mapped[bool] = mapped_column(Boolean, default=False, index=True)
    count: Mapped[int] = mapped_column(Integer, default=0)
    ok: Mapped[bool] = mapped_column(Boolean, default=True)
    error: Mapped[str | None] = mapped_column(Text, nullable=True)
    duration_ms: Mapped[float] = mapped_column(Float, default=0.0)
    ran_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, index=True
    )


class TrendValidation(Base):
    __tablename__ = "trend_validations"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=gen_uuid)
    level: Mapped[str] = mapped_column(String(20), index=True)
    label: Mapped[str] = mapped_column(String(160), index=True)

    status: Mapped[str] = mapped_column(
        String(20), index=True
    )  # validated/emerging/unconfirmed/noise
    confidence: Mapped[float] = mapped_column(Float, default=0.0)

    corroborating_platforms: Mapped[int] = mapped_column(Integer, default=0)
    live_platforms: Mapped[int] = mapped_column(Integer, default=0)
    supporting_signals: Mapped[int] = mapped_column(Integer, default=0)
    live_ratio: Mapped[float] = mapped_column(Float, default=0.0)
    sustained: Mapped[bool] = mapped_column(Boolean, default=False)

    reasons: Mapped[list] = mapped_column(JSON, default=list)
    computed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, index=True
    )
