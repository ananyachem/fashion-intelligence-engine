"""Command-line entrypoint for the Fashion Intelligence Engine.

Usage:
    python cli.py init        # create tables
    python cli.py run         # run the full pipeline (collect + analyze)
    python cli.py run --no-collect
    python cli.py collect [--platform reddit]
    python cli.py report      # print a short opportunities report
"""
from __future__ import annotations

import argparse

from sqlalchemy import select

from app.database import SessionLocal, init_db
from app.models import Opportunity, Product, TrendScore
from app.pipeline.collect import collect_signals
from app.pipeline.orchestrator import run_full_pipeline
from app.utils.logging import configure_logging


def _report(db) -> None:
    print("\n=== TOP EMERGING TRENDS ===")
    trends = db.scalars(
        select(TrendScore).order_by(TrendScore.trend_score.desc()).limit(10)
    ).all()
    for t in trends:
        print(f"  [{t.level:8}] {t.label:<32} score={t.trend_score:.3f} "
              f"stage={t.trend_stage} growth={t.growth_rate:.2f}")

    print("\n=== TOP OPPORTUNITIES ===")
    opps = db.scalars(
        select(Opportunity).order_by(Opportunity.opportunity_score.desc()).limit(10)
    ).all()
    for o in opps:
        print(f"  {o.opportunity_score:.3f} | {o.title:<42} | {o.trend_stage:9} | "
              f"${o.price_min:.0f}-${o.price_max:.0f} | ~{o.estimated_time_to_peak_weeks}w to peak")

    print("\n=== SAMPLE PRODUCT IDEAS ===")
    for p in db.scalars(select(Product).limit(3)).all():
        print(f"  • {p.name}\n    {p.tiktok_hook}")
    print()


def main() -> None:
    configure_logging()
    parser = argparse.ArgumentParser(description="Fashion Intelligence Engine CLI")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("init")
    run_p = sub.add_parser("run")
    run_p.add_argument("--no-collect", action="store_true")
    run_p.add_argument("--platform", default=None)
    col_p = sub.add_parser("collect")
    col_p.add_argument("--platform", default=None)
    sub.add_parser("report")

    args = parser.parse_args()
    init_db()
    db = SessionLocal()
    try:
        if args.command == "init":
            print("Database initialized.")
        elif args.command == "collect":
            print(f"Collected {collect_signals(db, platform=args.platform)} raw signals.")
        elif args.command == "run":
            summary = run_full_pipeline(
                db, collect=not args.no_collect, platform=args.platform
            )
            print("\nPipeline summary:")
            for k, v in summary.items():
                print(f"  {k}: {v}")
            _report(db)
        elif args.command == "report":
            _report(db)
    finally:
        db.close()


if __name__ == "__main__":
    main()
