"""Fashion Knowledge Graph adjacency tables (Phase 4)."""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import (
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base
from app.models.base import gen_uuid, utcnow

# node_type values
NODE_TYPES = (
    "color",
    "fabric",
    "style",
    "product_type",
    "aesthetic",
    "keyword",
    "pattern",
)


class KnowledgeGraphNode(Base):
    __tablename__ = "knowledge_graph_nodes"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=gen_uuid)
    node_type: Mapped[str] = mapped_column(String(20), index=True)
    name: Mapped[str] = mapped_column(String(80), index=True)

    mention_count: Mapped[int] = mapped_column(Integer, default=0)
    engagement_sum: Mapped[float] = mapped_column(Float, default=0.0)
    first_seen: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow
    )
    last_seen: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    __table_args__ = (UniqueConstraint("node_type", "name", name="uq_node_type_name"),)


class KnowledgeGraphEdge(Base):
    __tablename__ = "knowledge_graph_edges"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=gen_uuid)
    source_id: Mapped[str] = mapped_column(
        ForeignKey("knowledge_graph_nodes.id"), index=True
    )
    target_id: Mapped[str] = mapped_column(
        ForeignKey("knowledge_graph_nodes.id"), index=True
    )

    cooccurrence_count: Mapped[int] = mapped_column(Integer, default=0)
    weight: Mapped[float] = mapped_column(
        Float, default=0.0
    )  # normalized 0..1 strength
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow
    )

    source: Mapped["KnowledgeGraphNode"] = relationship(foreign_keys=[source_id])
    target: Mapped["KnowledgeGraphNode"] = relationship(foreign_keys=[target_id])

    __table_args__ = (UniqueConstraint("source_id", "target_id", name="uq_edge_pair"),)
