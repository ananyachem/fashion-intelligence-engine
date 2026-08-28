"""Raw + normalized signal tables (Phase 1 & 2)."""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import (
    JSON,
    Boolean,
    DateTime,
    Float,
    ForeignKey,
    Index,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base
from app.models.base import gen_uuid, utcnow


class RawSignal(Base):
    """Phase 1 output — untouched signal as collected from a platform."""

    __tablename__ = "raw_signals"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=gen_uuid)
    platform: Mapped[str] = mapped_column(String(50), index=True)
    signal_text: Mapped[str] = mapped_column(Text)
    signal_type: Mapped[str] = mapped_column(
        String(20), index=True
    )  # keyword/product/post/search
    timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    url: Mapped[str | None] = mapped_column(Text, nullable=True)
    engagement_metrics: Mapped[dict] = mapped_column(JSON, default=dict)
    signal_metadata: Mapped[dict] = mapped_column(
        JSON, default=dict
    )  # price/brand/category

    processed: Mapped[bool] = mapped_column(Boolean, default=False, index=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow
    )

    fashion_signal: Mapped["FashionSignal | None"] = relationship(
        back_populates="raw_signal", uselist=False
    )


class FashionSignal(Base):
    """Phase 2 output — normalized, queryable unified signal."""

    __tablename__ = "fashion_signals"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=gen_uuid)
    raw_signal_id: Mapped[str | None] = mapped_column(
        ForeignKey("raw_signals.id"), nullable=True, index=True
    )

    platform: Mapped[str] = mapped_column(String(50), index=True)
    text: Mapped[str] = mapped_column(Text)
    category: Mapped[str] = mapped_column(String(40), index=True, default="unknown")
    keywords: Mapped[list] = mapped_column(JSON, default=list)
    timestamp: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, index=True
    )
    source_url: Mapped[str | None] = mapped_column(Text, nullable=True)
    engagement_score: Mapped[float] = mapped_column(Float, default=0.0)
    region: Mapped[str] = mapped_column(String(40), default="global")
    raw_metadata: Mapped[dict] = mapped_column(JSON, default=dict)

    content_hash: Mapped[str] = mapped_column(String(40), index=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow
    )

    raw_signal: Mapped["RawSignal | None"] = relationship(
        back_populates="fashion_signal"
    )
    attributes: Mapped["AIAttributes | None"] = relationship(
        back_populates="signal", uselist=False
    )

    __table_args__ = (Index("ix_fashion_signal_platform_ts", "platform", "timestamp"),)
