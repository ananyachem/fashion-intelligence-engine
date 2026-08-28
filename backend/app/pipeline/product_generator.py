"""Phase 7: generate launch-ready print-on-demand designs from opportunities.

dangocloset is a Printify drop-shipping store: there is no warehouse, no MOQ and
no cut-and-sew manufacturing. Each "product" is a *graphic design* printed on a
blank garment (DTG) and fulfilled on demand. So this stage outputs, per
opportunity, the exact thing a designer/AI needs to ship a listing today:

  * the Printify blank to print on (+ live POD unit economics)
  * the print concept and placement
  * an AI art-generation prompt (Midjourney / DALL·E ready)
  * the demographic to target the ad spend at
  * Shopify copy + social hooks + SEO

Fully deterministic (no LLM required).
"""

from __future__ import annotations

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.models import Opportunity, Product
from app.pipeline.demographics import SPEND_TIERS, demographic_for
from app.utils.logging import get_logger

log = get_logger("pipeline.product")

# Aesthetic -> palette suggestions for the deterministic path.
PALETTES = {
    "coquette": ["butter yellow", "cream", "blush pink", "soft white"],
    "old money": ["sage green", "cream", "navy", "camel"],
    "quiet luxury": ["mocha brown", "ivory", "charcoal", "camel"],
    "y2k": ["hot pink", "baby blue", "silver", "lime"],
    "balletcore": ["blush pink", "cream", "soft white", "dusty rose"],
}

# Closest printable Printify blank per apparel category, with rough POD unit
# economics (base = what Printify charges you; retail = suggested store price).
# dangocloset prints graphics — non-printable cut-and-sew categories (dress,
# outerwear, bottom) are carried by the nearest print-friendly blank.
BLANKS = {
    "top": {
        "blank": "Bella+Canvas 3001 unisex tee",
        "method": "DTG",
        "base": 11.0,
        "retail": 30.0,
    },
    "set": {
        "blank": "Gildan 18000 sweatshirt",
        "method": "DTG",
        "base": 20.0,
        "retail": 44.0,
    },
    "outerwear": {
        "blank": "Gildan 18500 hoodie",
        "method": "DTG",
        "base": 24.0,
        "retail": 52.0,
    },
    "dress": {
        "blank": "Bella+Canvas 8413 fitted tee / slip-tee",
        "method": "DTG",
        "base": 13.0,
        "retail": 34.0,
    },
    "bottom": {
        "blank": "Bella+Canvas 3001 unisex tee (matching graphic set)",
        "method": "DTG",
        "base": 11.0,
        "retail": 30.0,
    },
    "footwear": {
        "blank": "AOP slip-on canvas shoes",
        "method": "all-over print",
        "base": 28.0,
        "retail": 62.0,
    },
    "accessory": {
        "blank": "Eco tote bag / dad cap",
        "method": "DTG / embroidery",
        "base": 12.0,
        "retail": 26.0,
    },
    "unknown": {
        "blank": "Comfort Colors 1717 heavyweight tee",
        "method": "DTG",
        "base": 12.0,
        "retail": 32.0,
    },
}

PLACEMENTS = {
    "coquette": "small left-chest motif + delicate back hem detail",
    "streetwear": "oversized back print + small front logo",
    "grunge": "oversized distressed front print",
    "old money": "subtle embroidered left-chest crest",
    "quiet luxury": "tonal small-scale front placement, no loud branding",
    "y2k": "centred glossy front graphic",
}


def _palette(opp: Opportunity) -> list[str]:
    base = PALETTES.get((opp.aesthetic or "").lower(), [])
    palette = []
    if opp.primary_color:
        palette.append(opp.primary_color)
    palette += [c for c in base if c != opp.primary_color]
    return palette[:4] or ["cream", "soft white", "camel", "charcoal"]


def _blank(opp: Opportunity) -> dict:
    return BLANKS.get(opp.category or "unknown", BLANKS["unknown"])


def _economics(opp: Opportunity, demo: dict) -> dict:
    blank = _blank(opp)
    # Anchor retail to the demographic's spend comfort zone, floored by blank cost.
    lo, hi = SPEND_TIERS[demo["spend"]]
    retail = round(max(blank["retail"], (lo + hi) / 2), 2)
    base = blank["base"]
    profit = round(retail - base, 2)
    margin = round(profit / retail, 2) if retail else 0.0
    return {
        "blank": blank["blank"],
        "print_method": blank["method"],
        "base_cost": base,
        "suggested_retail": retail,
        "profit_per_unit": profit,
        "margin": margin,
    }


def _art_prompt(opp: Opportunity, palette: list[str]) -> str:
    color = opp.primary_color or "neutral"
    aesthetic = opp.aesthetic or "trend-forward"
    pattern = (opp.components or {}).get("pattern") or "hand-drawn"
    pal = ", ".join(palette[:3])
    return (
        f"{aesthetic} graphic illustration for an apparel print, theme '{opp.title}', "
        f"{pattern} style, {color} dominant on a {pal} palette, isolated on a "
        f"transparent background, bold readable at chest size, screen-print-ready "
        f"vector look, high contrast, no mockup, no text unless integral — "
        f"4500x5400px 300dpi"
    )


def _heuristic_product(opp: Opportunity) -> dict:
    name_core = opp.title
    color = opp.primary_color or "neutral-toned"
    aesthetic = opp.aesthetic or "trend-forward"
    pt = opp.product_type or "piece"
    demo = demographic_for(opp.aesthetic)
    palette = _palette(opp)
    econ = _economics(opp, demo)
    placement = PLACEMENTS.get(
        (opp.aesthetic or "").lower(), "centred front print, 11–12in wide"
    )

    return {
        "name": f"The {name_core} — {aesthetic.title()} Print",
        "description": (
            f"A {aesthetic} graphic printed on a {econ['blank']}, themed around the "
            f"{color} {pt} trend. Print-on-demand via Printify — zero inventory. "
            f"Catches the {opp.trend_stage}-stage surge while competition is only "
            f"{opp.competition_score:.0%} saturated."
        ),
        "design_spec": {
            "product_type": pt,
            "primary_color": color,
            "aesthetic": aesthetic,
            "category": opp.category,
            "blank_product": econ["blank"],
            "print_method": econ["print_method"],
            "print_placement": placement,
            "print_concept": (
                f"{aesthetic} {color} motif inspired by '{opp.title}', sized for "
                f"{placement}."
            ),
            "art_prompt": _art_prompt(opp, palette),
            "demographic": {
                "age": demo["age_range"],
                "age_bracket": demo["age_bracket"],
                "gender": demo["gender"],
                "platforms": demo["platforms"],
                "region_skew": demo["region_skew"],
                "summary": demo["summary"],
            },
            "pod_economics": econ,
        },
        "color_palette": palette,
        "fabric_recommendations": [
            f"{econ['blank']} (ringspun cotton)",
            "offer 2–3 garment colorways that complement the print",
        ],
        "fit_recommendations": (
            f"Unisex S–3XL on the {econ['blank']}; size up for the oversized "
            f"{aesthetic} look the target customer expects."
        ),
        "manufacturing_notes": (
            f"Print-on-demand (Printify, {econ['print_method']}). No MOQ, no stock. "
            f"Base ${econ['base_cost']:.2f} → retail ${econ['suggested_retail']:.2f} "
            f"= ${econ['profit_per_unit']:.2f}/unit ({econ['margin']:.0%} margin). "
            f"Order one sample to QC the print before promoting."
        ),
        "target_audience": opp.target_audience,
        "instagram_caption": (
            f"the {color} {aesthetic} drop is live 🤍 #{aesthetic.replace(' ', '')} #fashiontrends"
        ),
        "tiktok_hook": (
            f"POV: you found the {aesthetic} {pt} graphic before everyone else 👀 "
            f"#{aesthetic.replace(' ', '')}"
        ),
        "seo_keywords": [
            f"{aesthetic} {pt}",
            f"{color} {pt}",
            f"{aesthetic} graphic tee",
            f"{aesthetic} aesthetic",
            f"{color} {opp.category}",
        ],
        "shopify_description": (
            f"Meet the {name_core}. A {aesthetic} graphic in covetable {color}, "
            f"printed on demand on a premium {econ['blank']} — the {aesthetic} piece "
            f"your customers are already searching for. Early-mover on a fast-rising "
            f"trend; list it before it peaks."
        ),
        "photoshoot_prompts": [
            f"Flat-lay mockup of the {color} {aesthetic} print on a {econ['blank']}, linen backdrop, soft daylight",
            f"Model in full {aesthetic} look wearing the printed tee, golden hour, {demo['age_range']} casting",
            f"Close-up of the print texture and {placement}",
        ],
        "source": "heuristic",
    }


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
        data = _heuristic_product(opp)
        db.add(
            Product(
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
            )
        )
        created += 1

    db.commit()
    log.info("generated %d products", created)
    return created


def create_product_for_opportunity(db: Session, opp: Opportunity) -> Product:
    """Create a product brief for one reviewed opportunity."""
    data = _heuristic_product(opp)
    product = Product(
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
    )
    db.add(product)
    db.flush()
    return product
