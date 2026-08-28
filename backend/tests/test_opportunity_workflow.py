import unittest

from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base
from app.models import Opportunity, TrendScore, TrendValidation
import app.models  # noqa: F401 - register all models with Base
from app.pipeline.opportunity_engine import generate_opportunities
from app.pipeline.product_generator import create_product_for_opportunity


class OpportunityWorkflowTests(unittest.TestCase):
    def setUp(self) -> None:
        engine = create_engine(
            "sqlite://",
            connect_args={"check_same_thread": False},
            poolclass=StaticPool,
            future=True,
        )
        Base.metadata.create_all(engine)
        self.Session = sessionmaker(
            bind=engine, autoflush=False, autocommit=False, future=True
        )

    def test_generate_opportunities_skips_noise_and_keeps_validation_evidence(
        self,
    ) -> None:
        with self.Session() as db:
            db.add_all(
                [
                    TrendScore(
                        level="product",
                        label="hat",
                        mention_frequency=0.8,
                        growth_rate=0.7,
                        engagement_velocity=0.9,
                        search_interest=0.6,
                        cross_platform_presence=0.75,
                        inverse_competition_density=0.7,
                        novelty_score=0.8,
                        trend_score=0.86,
                        trend_stage="rising",
                    ),
                    TrendScore(
                        level="product",
                        label="belt",
                        mention_frequency=0.2,
                        growth_rate=0.4,
                        engagement_velocity=0.2,
                        search_interest=0.1,
                        cross_platform_presence=0.1,
                        inverse_competition_density=0.4,
                        novelty_score=0.2,
                        trend_score=0.3,
                        trend_stage="early",
                    ),
                    TrendValidation(
                        level="product",
                        label="hat",
                        status="validated",
                        confidence=0.82,
                        corroborating_platforms=4,
                        live_platforms=3,
                        supporting_signals=12,
                        live_ratio=0.75,
                        sustained=True,
                        reasons=["corroborated across 4 platforms"],
                    ),
                    TrendValidation(
                        level="product",
                        label="belt",
                        status="noise",
                        confidence=0.1,
                        corroborating_platforms=1,
                        live_platforms=0,
                        supporting_signals=1,
                        live_ratio=0.0,
                        sustained=False,
                        reasons=["below noise floor"],
                    ),
                ]
            )
            db.commit()

            written = generate_opportunities(db)

            self.assertEqual(written, 1)
            opp = db.scalar(select(Opportunity))
            self.assertIsNotNone(opp)
            self.assertEqual(opp.title, "Hat")
            self.assertEqual(opp.components["_validation"]["status"], "validated")
            self.assertGreater(opp.opportunity_score, 0.0)

    def test_product_brief_contains_pod_art_prompt_and_economics(self) -> None:
        with self.Session() as db:
            opp = Opportunity(
                title="Butter Yellow Hat",
                product_type="hat",
                category="accessory",
                aesthetic="coquette",
                primary_color="butter yellow",
                fabric=None,
                target_audience="Women 16-24 on TikTok and Pinterest.",
                price_min=22,
                price_max=58,
                demand_score=0.82,
                competition_score=0.3,
                trend_stage="rising",
                estimated_time_to_peak_weeks=3,
                confidence_score=0.76,
                opportunity_score=0.71,
                components={
                    "aesthetic": "coquette",
                    "product_type": "hat",
                    "color": "butter yellow",
                },
                rationale="Rising-stage trend with cross-platform support.",
            )
            db.add(opp)
            db.commit()

            product = create_product_for_opportunity(db, opp)

            self.assertEqual(product.opportunity_id, opp.id)
            self.assertIn("art_prompt", product.design_spec)
            self.assertIn("pod_economics", product.design_spec)
            self.assertIn("No MOQ", product.manufacturing_notes)
            self.assertGreater(
                product.design_spec["pod_economics"]["profit_per_unit"], 0
            )


if __name__ == "__main__":
    unittest.main()
