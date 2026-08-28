"""Phase 4: build/refresh the Fashion Knowledge Graph from signal attributes.

Nodes are typed fashion concepts (color/fabric/style/product_type/aesthetic/
pattern). Edges encode co-occurrence strength within individual signals. The
graph is rebuilt from the full corpus each run (deterministic, no double-count)
which is appropriate for a daily batch over this volume.
"""

from __future__ import annotations

import itertools
import math
from collections import defaultdict

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.models import AIAttributes, FashionSignal
from app.models import KnowledgeGraphEdge, KnowledgeGraphNode
from app.models.base import utcnow
from app.utils.logging import get_logger

log = get_logger("pipeline.graph")


def _nodes_for(attr: AIAttributes) -> list[tuple[str, str]]:
    """Return (node_type, name) tuples for a signal's attributes."""
    out: list[tuple[str, str]] = []
    pairs = [
        ("color", attr.primary_color),
        ("color", attr.secondary_color),
        ("fabric", attr.fabric),
        ("pattern", attr.pattern),
        ("style", attr.style),
        ("aesthetic", attr.aesthetic),
        ("product_type", attr.product_type),
    ]
    for ntype, val in pairs:
        if val and isinstance(val, str):
            out.append((ntype, val.strip().lower()))
    # de-dup while preserving type/name uniqueness
    return list(dict.fromkeys(out))


def rebuild_graph(db: Session) -> dict[str, int]:
    """Rebuild nodes + edges. Returns counts."""
    # Pull signals joined to their attributes.
    rows = db.execute(
        select(FashionSignal, AIAttributes).join(
            AIAttributes, AIAttributes.fashion_signal_id == FashionSignal.id
        )
    ).all()

    node_mentions: dict[tuple[str, str], int] = defaultdict(int)
    node_engagement: dict[tuple[str, str], float] = defaultdict(float)
    edge_counts: dict[tuple[tuple, tuple], int] = defaultdict(int)

    for signal, attr in rows:
        nodes = _nodes_for(attr)
        for n in nodes:
            node_mentions[n] += 1
            node_engagement[n] += signal.engagement_score
        for a, b in itertools.combinations(sorted(nodes), 2):
            edge_counts[(a, b)] += 1

    # Wipe and rebuild (edges first for FK safety).
    db.execute(delete(KnowledgeGraphEdge))
    db.execute(delete(KnowledgeGraphNode))
    db.flush()

    now = utcnow()
    node_objs: dict[tuple[str, str], KnowledgeGraphNode] = {}
    for (ntype, name), count in node_mentions.items():
        node = KnowledgeGraphNode(
            node_type=ntype,
            name=name,
            mention_count=count,
            engagement_sum=round(node_engagement[(ntype, name)], 4),
            first_seen=now,
            last_seen=now,
        )
        db.add(node)
        node_objs[(ntype, name)] = node
    db.flush()  # assign ids

    edges = 0
    for (a, b), co in edge_counts.items():
        src, tgt = node_objs[a], node_objs[b]
        # cosine-like co-occurrence strength in 0..1
        denom = math.sqrt(src.mention_count * tgt.mention_count) or 1.0
        weight = round(min(1.0, co / denom), 4)
        # store both directions for easy neighbor queries
        for s, t in ((src, tgt), (tgt, src)):
            db.add(
                KnowledgeGraphEdge(
                    source_id=s.id,
                    target_id=t.id,
                    cooccurrence_count=co,
                    weight=weight,
                    updated_at=now,
                )
            )
            edges += 1

    db.commit()
    result = {"nodes": len(node_objs), "edges": edges}
    log.info("knowledge graph rebuilt: %s", result)
    return result


def neighbors(db: Session, node_id: str, limit: int = 12) -> list[dict]:
    """Top weighted neighbors of a node — used by the API/UI."""
    rows = db.execute(
        select(KnowledgeGraphEdge, KnowledgeGraphNode)
        .join(KnowledgeGraphNode, KnowledgeGraphEdge.target_id == KnowledgeGraphNode.id)
        .where(KnowledgeGraphEdge.source_id == node_id)
        .order_by(KnowledgeGraphEdge.weight.desc())
        .limit(limit)
    ).all()
    return [
        {
            "id": node.id,
            "name": node.name,
            "node_type": node.node_type,
            "weight": edge.weight,
            "cooccurrence_count": edge.cooccurrence_count,
        }
        for edge, node in rows
    ]
