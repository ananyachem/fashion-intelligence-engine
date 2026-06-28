"""Pydantic v2 schemas mapped from ORM models."""
from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict


class _ORM(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class AttributesOut(_ORM):
    product_type: str | None = None
    primary_color: str | None = None
    secondary_color: str | None = None
    fabric: str | None = None
    pattern: str | None = None
    fit: str | None = None
    silhouette: str | None = None
    neckline: str | None = None
    sleeve_length: str | None = None
    garment_length: str | None = None
    style: str | None = None
    aesthetic: str | None = None
    season: str | None = None
    occasion: str | None = None
    target_gender: str | None = None
    confidence_score: float
    source: str


class SignalOut(_ORM):
    id: str
    platform: str
    text: str
    category: str
    keywords: list[str]
    timestamp: datetime
    source_url: str | None = None
    engagement_score: float
    region: str
    attributes: AttributesOut | None = None


class TrendOut(_ORM):
    id: str
    level: str
    label: str
    mention_frequency: float
    growth_rate: float
    engagement_velocity: float
    search_interest: float
    cross_platform_presence: float
    inverse_competition_density: float
    novelty_score: float
    trend_score: float
    trend_stage: str
    computed_at: datetime


class OpportunityOut(_ORM):
    id: str
    title: str
    product_type: str | None = None
    category: str | None = None
    aesthetic: str | None = None
    primary_color: str | None = None
    fabric: str | None = None
    target_audience: str | None = None
    price_min: float
    price_max: float
    demand_score: float
    competition_score: float
    trend_stage: str
    estimated_time_to_peak_weeks: int
    confidence_score: float
    opportunity_score: float
    components: dict[str, Any]
    rationale: str | None = None
    created_at: datetime


class ProductOut(_ORM):
    id: str
    opportunity_id: str | None = None
    name: str
    description: str | None = None
    design_spec: dict[str, Any]
    color_palette: list[Any]
    fabric_recommendations: list[Any]
    fit_recommendations: str | None = None
    manufacturing_notes: str | None = None
    target_audience: str | None = None
    instagram_caption: str | None = None
    tiktok_hook: str | None = None
    seo_keywords: list[Any]
    shopify_description: str | None = None
    photoshoot_prompts: list[Any]
    source: str
    created_at: datetime


class CompetitorOut(_ORM):
    id: str
    name: str
    new_product_frequency: float
    product_count: int
    color_usage: dict[str, Any]
    aesthetic_focus: dict[str, Any]
    pricing_bands: dict[str, Any]
    saturation_score: float
    updated_at: datetime


class GraphNodeOut(_ORM):
    id: str
    node_type: str
    name: str
    mention_count: int
    engagement_sum: float


class GraphEdgeOut(BaseModel):
    source: str
    target: str
    weight: float
    cooccurrence_count: int


class PipelineResult(BaseModel):
    collected: int | None = None
    normalized: int
    attributes_extracted: int
    graph: dict[str, int]
    trends_computed: int
    opportunities: int
    products: int
    competitors: int
    elapsed_seconds: float
