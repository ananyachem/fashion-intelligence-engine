"""Trend scores per graph node / level (Phase 5)."""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import DateTime, Float, ForeignKey, Index, String
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base
from app.models.base import gen_uuid, utcnow

TREND_STAGES = ("early", "rising", "peak", "declining")
TREND_LEVELS = ("product", "color", "fabric", "aesthetic", "style", "cluster")


class TrendScore(Base):
    __tablename__ = "trend_scores"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=gen_uuid)
    node_id: Mapped[str | None] = mapped_column(
        ForeignKey("knowledge_graph_nodes.id"), nullable=True, index=True
    )
    level: Mapped[str] = mapped_column(
        String(20), index=True
    )  # product/color/.../cluster
    label: Mapped[str] = mapped_column(
        String(160), index=True
    )  # human-readable name / cluster

    mention_frequency: Mapped[float] = mapped_column(Float, default=0.0)
    growth_rate: Mapped[float] = mapped_column(Float, default=0.0)
    engagement_velocity: Mapped[float] = mapped_column(Float, default=0.0)
    search_interest: Mapped[float] = mapped_column(Float, default=0.0)
    cross_platform_presence: Mapped[float] = mapped_column(Float, default=0.0)
    inverse_competition_density: Mapped[float] = mapped_column(Float, default=0.0)
    novelty_score: Mapped[float] = mapped_column(Float, default=0.0)

    trend_score: Mapped[float] = mapped_column(Float, default=0.0, index=True)
    trend_stage: Mapped[str] = mapped_column(String(20), default="early", index=True)

    computed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, index=True
    )

    __table_args__ = (Index("ix_trend_level_score", "level", "trend_score"),)
