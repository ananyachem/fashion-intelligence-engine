"""Competitor intelligence (Phase 9)."""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import JSON, DateTime, Float, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base
from app.models.base import gen_uuid, utcnow


class Competitor(Base):
    __tablename__ = "competitors"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=gen_uuid)
    name: Mapped[str] = mapped_column(String(80), unique=True, index=True)

    new_product_frequency: Mapped[float] = mapped_column(
        Float, default=0.0
    )  # items/week
    product_count: Mapped[int] = mapped_column(Integer, default=0)
    color_usage: Mapped[dict] = mapped_column(JSON, default=dict)  # {color: share}
    aesthetic_focus: Mapped[dict] = mapped_column(JSON, default=dict)
    pricing_bands: Mapped[dict] = mapped_column(JSON, default=dict)  # {low,mid,high}
    saturation_score: Mapped[float] = mapped_column(Float, default=0.0)

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow
    )
