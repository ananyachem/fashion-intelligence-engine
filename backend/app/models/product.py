"""AI-generated product designs (Phase 7)."""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import JSON, DateTime, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base
from app.models.base import gen_uuid, utcnow


class Product(Base):
    __tablename__ = "products"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=gen_uuid)
    opportunity_id: Mapped[str | None] = mapped_column(
        ForeignKey("opportunities.id"), nullable=True, index=True
    )

    name: Mapped[str] = mapped_column(String(200), index=True)
    description: Mapped[str | None] = mapped_column(Text)
    design_spec: Mapped[dict] = mapped_column(JSON, default=dict)
    color_palette: Mapped[list] = mapped_column(JSON, default=list)
    fabric_recommendations: Mapped[list] = mapped_column(JSON, default=list)
    fit_recommendations: Mapped[str | None] = mapped_column(Text)
    manufacturing_notes: Mapped[str | None] = mapped_column(Text)
    target_audience: Mapped[str | None] = mapped_column(Text)

    instagram_caption: Mapped[str | None] = mapped_column(Text)
    tiktok_hook: Mapped[str | None] = mapped_column(Text)
    seo_keywords: Mapped[list] = mapped_column(JSON, default=list)
    shopify_description: Mapped[str | None] = mapped_column(Text)
    photoshoot_prompts: Mapped[list] = mapped_column(JSON, default=list)

    source: Mapped[str] = mapped_column(
        String(20), default="heuristic"
    )  # openai|heuristic
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, index=True
    )

    opportunity: Mapped["Opportunity | None"] = relationship(back_populates="products")
