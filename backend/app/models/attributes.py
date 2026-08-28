"""AI-extracted structured fashion attributes (Phase 3)."""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import JSON, DateTime, Float, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base
from app.models.base import gen_uuid, utcnow


class AIAttributes(Base):
    __tablename__ = "ai_attributes"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=gen_uuid)
    fashion_signal_id: Mapped[str] = mapped_column(
        ForeignKey("fashion_signals.id"), index=True, unique=True
    )

    product_type: Mapped[str | None] = mapped_column(String(60), index=True)
    primary_color: Mapped[str | None] = mapped_column(String(40), index=True)
    secondary_color: Mapped[str | None] = mapped_column(String(40))
    fabric: Mapped[str | None] = mapped_column(String(40), index=True)
    pattern: Mapped[str | None] = mapped_column(String(40))
    fit: Mapped[str | None] = mapped_column(String(40))
    silhouette: Mapped[str | None] = mapped_column(String(40))
    neckline: Mapped[str | None] = mapped_column(String(40))
    sleeve_length: Mapped[str | None] = mapped_column(String(40))
    garment_length: Mapped[str | None] = mapped_column(String(40))
    style: Mapped[str | None] = mapped_column(String(60))
    aesthetic: Mapped[str | None] = mapped_column(String(60), index=True)
    season: Mapped[str | None] = mapped_column(String(20))
    occasion: Mapped[str | None] = mapped_column(String(40))
    target_gender: Mapped[str | None] = mapped_column(String(20))

    confidence_score: Mapped[float] = mapped_column(Float, default=0.0)
    source: Mapped[str] = mapped_column(
        String(20), default="heuristic"
    )  # openai|heuristic
    raw: Mapped[dict] = mapped_column(JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow
    )

    signal: Mapped["FashionSignal"] = relationship(back_populates="attributes")
