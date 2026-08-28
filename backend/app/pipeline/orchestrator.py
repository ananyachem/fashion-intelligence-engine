"""End-to-end pipeline orchestration (the 'Run AI analysis' button).

Daily behaviour:
  1. Collect new signals
  2. Normalize them
  3. Extract fashion attributes (AI)
  4. Update knowledge graph
  5. Recalculate trend scores
  6. Generate opportunities
  7. Output product ideas
  8. Analyze competitors
"""

from __future__ import annotations

import time

from sqlalchemy.orm import Session

from app.pipeline.collect import collect_signals
from app.pipeline.competitors import analyze_competitors
from app.pipeline.extract import extract_attributes
from app.pipeline.knowledge_graph import rebuild_graph
from app.pipeline.normalize import normalize_signals
from app.pipeline.opportunity_engine import generate_opportunities
from app.pipeline.product_generator import generate_products
from app.pipeline.trend_engine import compute_trends
from app.pipeline.validation import validate_trends
from app.utils.logging import get_logger

log = get_logger("pipeline.orchestrator")


def run_full_pipeline(
    db: Session,
    *,
    collect: bool = True,
    platform: str | None = None,
    generate_products_count: int = 15,
) -> dict:
    """Run the whole pipeline and return a stage-by-stage summary."""
    started = time.time()
    summary: dict = {}

    if collect:
        summary["collected"] = collect_signals(db, platform=platform)
    summary["normalized"] = normalize_signals(db)
    summary["attributes_extracted"] = extract_attributes(db)
    summary["graph"] = rebuild_graph(db)
    summary["trends_computed"] = compute_trends(db)
    summary["trends_validated"] = validate_trends(db)
    summary["opportunities"] = generate_opportunities(db)
    summary["products"] = generate_products(db, top_n=generate_products_count)
    summary["competitors"] = analyze_competitors(db)

    summary["elapsed_seconds"] = round(time.time() - started, 2)
    log.info("pipeline complete: %s", summary)
    return summary
