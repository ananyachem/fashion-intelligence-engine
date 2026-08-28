"""Business opportunities derived from trends (Phase 6)."""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import JSON, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base
from app.models.base import gen_uuid, utcnow


class Opportunity(Base):
    __tablename__ = "opportunities"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=gen_uuid)

    title: Mapped[str] = mapped_column(String(200), index=True)  # product idea
    product_type: Mapped[str | None] = mapped_column(String(60), index=True)
    category: Mapped[str | None] = mapped_column(String(40), index=True)
    aesthetic: Mapped[str | None] = mapped_column(String(60), index=True)
    primary_color: Mapped[str | None] = mapped_column(String(40))
    fabric: Mapped[str | None] = mapped_column(String(40))

    target_audience: Mapped[str | None] = mapped_column(Text)
    price_min: Mapped[float] = mapped_column(Float, default=0.0)
    price_max: Mapped[float] = mapped_column(Float, default=0.0)

    demand_score: Mapped[float] = mapped_column(Float, default=0.0)
    competition_score: Mapped[float] = mapped_column(Float, default=0.0)
    trend_stage: Mapped[str] = mapped_column(String(20), default="early", index=True)
    estimated_time_to_peak_weeks: Mapped[int] = mapped_column(Integer, default=0)
    confidence_score: Mapped[float] = mapped_column(Float, default=0.0)
    opportunity_score: Mapped[float] = mapped_column(Float, default=0.0, index=True)

    components: Mapped[dict] = mapped_column(
        JSON, default=dict
    )  # color/fabric/style cluster
    rationale: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, index=True
    )

    products: Mapped[list["Product"]] = relationship(back_populates="opportunity")
    decision: Mapped["OpportunityDecision | None"] = relationship(
        back_populates="opportunity",
        cascade="all, delete-orphan",
        uselist=False,
    )


class OpportunityDecision(Base):
    """Operator review state for an opportunity.

    Opportunities are regenerated from trends, so review state is kept separate
    from scoring fields. This makes the operator workflow auditable without
    changing the trend engine's outputs.
    """

    __tablename__ = "opportunity_decisions"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=gen_uuid)
    opportunity_id: Mapped[str] = mapped_column(
        ForeignKey("opportunities.id"), unique=True, index=True
    )
    status: Mapped[str] = mapped_column(String(20), default="reviewed", index=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    converted_product_id: Mapped[str | None] = mapped_column(
        ForeignKey("products.id"), nullable=True, index=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, onupdate=utcnow, index=True
    )

    opportunity: Mapped["Opportunity"] = relationship(back_populates="decision")
