"""Knowledge graph endpoints (nodes, neighbors, full graph for visualization)."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import KnowledgeGraphEdge, KnowledgeGraphNode
from app.pipeline.knowledge_graph import neighbors as graph_neighbors
from app.schemas import GraphNodeOut

router = APIRouter()


@router.get("/nodes", response_model=list[GraphNodeOut])
def list_nodes(
    node_type: str | None = Query(None),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db),
):
    stmt = select(KnowledgeGraphNode)
    if node_type:
        stmt = stmt.where(KnowledgeGraphNode.node_type == node_type)
    stmt = stmt.order_by(KnowledgeGraphNode.mention_count.desc()).limit(limit)
    return db.scalars(stmt).all()


@router.get("/nodes/{node_id}/neighbors")
def node_neighbors(
    node_id: str, limit: int = Query(12, ge=1, le=50), db: Session = Depends(get_db)
):
    node = db.get(KnowledgeGraphNode, node_id)
    if not node:
        raise HTTPException(404, "node not found")
    return {
        "node": GraphNodeOut.model_validate(node),
        "neighbors": graph_neighbors(db, node_id, limit=limit),
    }


@router.get("")
def full_graph(
    min_weight: float = Query(0.0, ge=0.0, le=1.0),
    max_nodes: int = Query(60, ge=5, le=300),
    db: Session = Depends(get_db),
):
    """Nodes + edges shaped for a force-directed graph visualization."""
    nodes = db.scalars(
        select(KnowledgeGraphNode)
        .order_by(KnowledgeGraphNode.mention_count.desc())
        .limit(max_nodes)
    ).all()
    keep = {n.id for n in nodes}

    edges = db.scalars(
        select(KnowledgeGraphEdge).where(KnowledgeGraphEdge.weight >= min_weight)
    ).all()
    # de-duplicate the bidirectional edges, keep only those between kept nodes
    seen: set[frozenset[str]] = set()
    edge_out = []
    for e in edges:
        if e.source_id not in keep or e.target_id not in keep:
            continue
        key = frozenset((e.source_id, e.target_id))
        if key in seen:
            continue
        seen.add(key)
        edge_out.append(
            {
                "source": e.source_id,
                "target": e.target_id,
                "weight": e.weight,
                "cooccurrence_count": e.cooccurrence_count,
            }
        )

    return {
        "nodes": [
            {
                "id": n.id,
                "name": n.name,
                "node_type": n.node_type,
                "mention_count": n.mention_count,
            }
            for n in nodes
        ],
        "edges": edge_out,
    }
