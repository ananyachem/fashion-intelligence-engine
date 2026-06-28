"""Phase 7: generate launch-ready product designs from opportunities.

OpenAI produces richer copy when configured; otherwise a deterministic
template engine generates a complete, usable product brief from the
opportunity's components.
"""
from __future__ import annotations

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.ai import get_ai_client
from app.ai.client import AINotAvailable
from app.models import Opportunity, Product
from app.utils.logging import get_logger

log = get_logger("pipeline.product")

_SYSTEM = (
    "You are a senior apparel product developer and DTC marketer. Given a "
    "fashion opportunity, output a launch-ready product brief as JSON with keys: "
    "name, description, design_spec (object), color_palette (array), "
    "fabric_recommendations (array), fit_recommendations (string), "
    "manufacturing_notes (string), target_audience (string), "
    "instagram_caption (string), tiktok_hook (string), seo_keywords (array), "
    "shopify_description (string), photoshoot_prompts (array). Be specific and "
    "commercial."
)

# Aesthetic -> palette suggestions for the heuristic path.
PALETTES = {
    "coquette": ["butter yellow", "cream", "blush pink", "soft white"],
    "old money": ["sage green", "cream", "navy", "camel"],
    "quiet luxury": ["mocha brown", "ivory", "charcoal", "camel"],
    "y2k": ["hot pink", "baby blue", "silver", "lime"],
    "balletcore": ["blush pink", "cream", "soft white", "dusty rose"],
}


def _palette(opp: Opportunity) -> list[str]:
    base = PALETTES.get((opp.aesthetic or "").lower(), [])
    palette = []
    if opp.primary_color:
        palette.append(opp.primary_color)
    palette += [c for c in base if c != opp.primary_color]
    return palette[:4] or ["cream", "soft white", "camel", "charcoal"]


def _heuristic_product(opp: Opportunity) -> dict:
    name_core = opp.title
    color = opp.primary_color or "neutral-toned"
    fabric = opp.fabric or "breathable woven"
    aesthetic = opp.aesthetic or "trend-forward"
    pt = opp.product_type or "piece"

    return {
        "name": f"The {name_core} — {aesthetic.title()} Edit",
        "description": (
            f"A {color} {fabric} {pt} engineered for the {aesthetic} aesthetic. "
            f"Designed to capture the {opp.trend_stage}-stage demand surge while "
            f"competition is still {opp.competition_score:.0%} saturated."
        ),
        "design_spec": {
            "product_type": pt,
            "primary_color": color,
            "fabric": fabric,
            "aesthetic": aesthetic,
            "category": opp.category,
            "key_details": ["clean tailored lines", "versatile day-to-night styling"],
        },
        "color_palette": _palette(opp),
        "fabric_recommendations": [fabric, "cotton-linen blend", "lined where structure is needed"],
        "fit_recommendations": (
            f"True-to-size with a flattering silhouette; offer XS–XXL. "
            f"Lean into a {aesthetic} silhouette for the target customer."
        ),
        "manufacturing_notes": (
            f"Target landed cost to support a ${opp.price_min:.0f}–${opp.price_max:.0f} "
            f"retail band at 60%+ margin. MOQ 150–300 units; sample 2 colorways first."
        ),
        "target_audience": opp.target_audience,
        "instagram_caption": (
            f"the {color} {pt} of the season is here 🤍 #{aesthetic.replace(' ', '')} #fashiontrends"
        ),
        "tiktok_hook": (
            f"POV: you found the {color} {pt} before everyone else did 👀 "
            f"#{aesthetic.replace(' ', '')}"
        ),
        "seo_keywords": [
            f"{color} {pt}", f"{aesthetic} {pt}", f"{fabric} {pt}",
            f"{aesthetic} outfit", f"{color} {opp.category}",
        ],
        "shopify_description": (
            f"Meet the {name_core}. Cut from {fabric} in a covetable {color}, this "
            f"{pt} is the {aesthetic} staple your customers are already searching for. "
            f"An early-mover piece on a fast-rising trend — stock it before it peaks."
        ),
        "photoshoot_prompts": [
            f"Editorial flat-lay of a {color} {fabric} {pt} on linen backdrop, soft daylight",
            f"Model styled in full {aesthetic} look featuring the {pt}, golden hour",
            f"Close-up texture shot of {fabric} fabric and key details",
        ],
        "source": "heuristic",
    }


def _ai_product(opp: Opportunity) -> dict | None:
    client = get_ai_client()
    user = (
        f"Opportunity: {opp.title}\nProduct type: {opp.product_type}\n"
        f"Category: {opp.category}\nAesthetic: {opp.aesthetic}\n"
        f"Primary color: {opp.primary_color}\nFabric: {opp.fabric}\n"
        f"Price band: ${opp.price_min:.0f}-${opp.price_max:.0f}\n"
        f"Trend stage: {opp.trend_stage}\nTarget: {opp.target_audience}"
    )
    try:
        data = client.complete_json(_SYSTEM, user, max_tokens=1200)
    except AINotAvailable:
        return None
    data["source"] = "openai"
    return data


def generate_products(db: Session, top_n: int = 15) -> int:
    opps = db.scalars(
        select(Opportunity).order_by(Opportunity.opportunity_score.desc()).limit(top_n)
    ).all()
    # Products are derived artifacts — regenerate cleanly each run so they never
    # orphan against the freshly rebuilt opportunity set.
    db.execute(delete(Product))
    db.flush()

    created = 0
    for opp in opps:
        data = _ai_product(opp) or _heuristic_product(opp)
        db.add(Product(
            opportunity_id=opp.id,
            name=data.get("name", opp.title),
            description=data.get("description"),
            design_spec=data.get("design_spec", {}),
            color_palette=data.get("color_palette", []),
            fabric_recommendations=data.get("fabric_recommendations", []),
            fit_recommendations=data.get("fit_recommendations"),
            manufacturing_notes=data.get("manufacturing_notes"),
            target_audience=data.get("target_audience"),
            instagram_caption=data.get("instagram_caption"),
            tiktok_hook=data.get("tiktok_hook"),
            seo_keywords=data.get("seo_keywords", []),
            shopify_description=data.get("shopify_description"),
            photoshoot_prompts=data.get("photoshoot_prompts", []),
            source=data.get("source", "heuristic"),
        ))
        created += 1

    db.commit()
    log.info("generated %d products", created)
    return created
