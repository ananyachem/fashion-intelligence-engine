"""Demographic targeting engine.

Maps fashion aesthetics → the audience most likely to buy them, so dangocloset
can decide *who* to target each print-on-demand design at. This is deliberately
deterministic (no LLM) and editorialised from current social-commerce behaviour.

Each profile answers: who buys this, how old are they, where do they hang out,
how much will they spend, and where (geographically) the demand skews.
"""

from __future__ import annotations

from typing import Any

# Age bracket buckets used everywhere so the frontend can aggregate cleanly.
AGE_BRACKETS = ["13-17", "18-24", "25-34", "35-44", "45+"]

# Spending tiers map to a rough POD retail comfort zone (USD).
SPEND_TIERS = {
    "value": (22, 32),
    "mid": (28, 42),
    "premium": (38, 64),
}

_DEFAULT = {
    "age_bracket": "18-24",
    "age_range": "18-26",
    "gender": "women",
    "gender_split": {"women": 0.78, "men": 0.14, "unisex": 0.08},
    "platforms": ["tiktok", "instagram", "pinterest"],
    "spend": "mid",
    "region_skew": ["us", "uk", "canada", "australia"],
    "summary": "Gen-Z & younger-millennial women following emerging fashion trends.",
}

# aesthetic -> demographic profile
AESTHETIC_DEMOGRAPHICS: dict[str, dict[str, Any]] = {
    "coquette": {
        "age_bracket": "18-24",
        "age_range": "16-24",
        "gender": "women",
        "gender_split": {"women": 0.93, "men": 0.03, "unisex": 0.04},
        "platforms": ["tiktok", "pinterest", "instagram"],
        "spend": "mid",
        "region_skew": ["us", "uk", "philippines", "brazil"],
        "summary": "Gen-Z women into hyper-feminine, bows-and-lace romance.",
    },
    "balletcore": {
        "age_bracket": "18-24",
        "age_range": "16-26",
        "gender": "women",
        "gender_split": {"women": 0.9, "men": 0.04, "unisex": 0.06},
        "platforms": ["pinterest", "tiktok", "instagram"],
        "spend": "mid",
        "region_skew": ["us", "uk", "france", "canada"],
        "summary": "Young women chasing soft, balletic, 'clean-feminine' looks.",
    },
    "y2k": {
        "age_bracket": "18-24",
        "age_range": "15-23",
        "gender": "women",
        "gender_split": {"women": 0.82, "men": 0.1, "unisex": 0.08},
        "platforms": ["tiktok", "instagram"],
        "spend": "value",
        "region_skew": ["us", "uk", "mexico", "brazil"],
        "summary": "Gen-Z nostalgia buyers; price-sensitive, trend-fast.",
    },
    "barbiecore": {
        "age_bracket": "18-24",
        "age_range": "16-28",
        "gender": "women",
        "gender_split": {"women": 0.92, "men": 0.04, "unisex": 0.04},
        "platforms": ["tiktok", "instagram"],
        "spend": "mid",
        "region_skew": ["us", "uk", "australia"],
        "summary": "Hot-pink maximalist Gen-Z / young-millennial women.",
    },
    "tomato girl": {
        "age_bracket": "25-34",
        "age_range": "20-32",
        "gender": "women",
        "gender_split": {"women": 0.9, "men": 0.04, "unisex": 0.06},
        "platforms": ["instagram", "pinterest", "tiktok"],
        "spend": "mid",
        "region_skew": ["us", "italy", "spain", "uk"],
        "summary": "Millennial women romanticising Mediterranean summer.",
    },
    "old money": {
        "age_bracket": "25-34",
        "age_range": "24-40",
        "gender": "unisex",
        "gender_split": {"women": 0.58, "men": 0.36, "unisex": 0.06},
        "platforms": ["instagram", "pinterest"],
        "spend": "premium",
        "region_skew": ["us", "uk", "france", "uae"],
        "summary": "Aspirational millennials wanting understated luxury cues.",
    },
    "quiet luxury": {
        "age_bracket": "25-34",
        "age_range": "26-42",
        "gender": "unisex",
        "gender_split": {"women": 0.6, "men": 0.34, "unisex": 0.06},
        "platforms": ["instagram", "pinterest"],
        "spend": "premium",
        "region_skew": ["us", "uk", "germany", "uae"],
        "summary": "Affluent millennials buying minimalist, logo-free pieces.",
    },
    "clean girl": {
        "age_bracket": "18-24",
        "age_range": "18-30",
        "gender": "women",
        "gender_split": {"women": 0.88, "men": 0.06, "unisex": 0.06},
        "platforms": ["tiktok", "instagram"],
        "spend": "mid",
        "region_skew": ["us", "uk", "canada", "australia"],
        "summary": "Minimal-effort, polished young women; slogan-light designs.",
    },
    "minimalist": {
        "age_bracket": "25-34",
        "age_range": "22-38",
        "gender": "unisex",
        "gender_split": {"women": 0.6, "men": 0.32, "unisex": 0.08},
        "platforms": ["instagram", "pinterest"],
        "spend": "mid",
        "region_skew": ["us", "germany", "japan", "uk"],
        "summary": "Design-led millennials wanting restrained, typographic prints.",
    },
    "streetwear": {
        "age_bracket": "18-24",
        "age_range": "16-30",
        "gender": "unisex",
        "gender_split": {"women": 0.4, "men": 0.5, "unisex": 0.1},
        "platforms": ["instagram", "tiktok"],
        "spend": "mid",
        "region_skew": ["us", "uk", "japan", "germany"],
        "summary": "Hype-aware young men & women; bold graphics convert best.",
    },
    "downtown": {
        "age_bracket": "18-24",
        "age_range": "18-29",
        "gender": "unisex",
        "gender_split": {"women": 0.55, "men": 0.38, "unisex": 0.07},
        "platforms": ["tiktok", "instagram"],
        "spend": "mid",
        "region_skew": ["us", "uk"],
        "summary": "Urban Gen-Z; ironic, scene-y graphic tees.",
    },
    "indie sleaze": {
        "age_bracket": "18-24",
        "age_range": "18-28",
        "gender": "unisex",
        "gender_split": {"women": 0.52, "men": 0.4, "unisex": 0.08},
        "platforms": ["tiktok", "instagram"],
        "spend": "value",
        "region_skew": ["us", "uk"],
        "summary": "Nostalgic Gen-Z; grungy, flash-photo aesthetic.",
    },
    "grunge": {
        "age_bracket": "18-24",
        "age_range": "15-26",
        "gender": "unisex",
        "gender_split": {"women": 0.55, "men": 0.38, "unisex": 0.07},
        "platforms": ["tiktok", "instagram"],
        "spend": "value",
        "region_skew": ["us", "uk", "germany"],
        "summary": "Alt Gen-Z; band-tee and distressed graphic energy.",
    },
    "preppy": {
        "age_bracket": "13-17",
        "age_range": "13-24",
        "gender": "women",
        "gender_split": {"women": 0.74, "men": 0.2, "unisex": 0.06},
        "platforms": ["tiktok", "instagram"],
        "spend": "mid",
        "region_skew": ["us", "uk"],
        "summary": "Teen & college prep; clean monogram/collegiate prints.",
    },
    "dark academia": {
        "age_bracket": "18-24",
        "age_range": "17-30",
        "gender": "unisex",
        "gender_split": {"women": 0.66, "men": 0.28, "unisex": 0.06},
        "platforms": ["pinterest", "instagram", "tiktok"],
        "spend": "mid",
        "region_skew": ["us", "uk", "germany", "italy"],
        "summary": "Bookish Gen-Z; literary, vintage-scholar motifs.",
    },
    "light academia": {
        "age_bracket": "18-24",
        "age_range": "17-30",
        "gender": "women",
        "gender_split": {"women": 0.74, "men": 0.2, "unisex": 0.06},
        "platforms": ["pinterest", "instagram"],
        "spend": "mid",
        "region_skew": ["us", "uk", "france"],
        "summary": "Soft-scholar young women; warm vintage typography.",
    },
    "cottagecore": {
        "age_bracket": "18-24",
        "age_range": "16-32",
        "gender": "women",
        "gender_split": {"women": 0.86, "men": 0.06, "unisex": 0.08},
        "platforms": ["pinterest", "tiktok", "instagram"],
        "spend": "mid",
        "region_skew": ["us", "uk", "canada"],
        "summary": "Cosy-rural young women; botanical & folk illustration.",
    },
    "fairycore": {
        "age_bracket": "13-17",
        "age_range": "14-24",
        "gender": "women",
        "gender_split": {"women": 0.85, "men": 0.06, "unisex": 0.09},
        "platforms": ["pinterest", "tiktok"],
        "spend": "value",
        "region_skew": ["us", "uk"],
        "summary": "Teen women; whimsical, ethereal nature graphics.",
    },
    "whimsigoth": {
        "age_bracket": "25-34",
        "age_range": "20-36",
        "gender": "women",
        "gender_split": {"women": 0.83, "men": 0.09, "unisex": 0.08},
        "platforms": ["pinterest", "instagram", "tiktok"],
        "spend": "mid",
        "region_skew": ["us", "uk"],
        "summary": "Mystical millennial women; celestial / tarot motifs.",
    },
    "boho": {
        "age_bracket": "25-34",
        "age_range": "24-44",
        "gender": "women",
        "gender_split": {"women": 0.84, "men": 0.08, "unisex": 0.08},
        "platforms": ["pinterest", "instagram"],
        "spend": "mid",
        "region_skew": ["us", "australia", "uk"],
        "summary": "Free-spirited millennial women; earthy, festival prints.",
    },
    "bohemian": {
        "age_bracket": "25-34",
        "age_range": "24-44",
        "gender": "women",
        "gender_split": {"women": 0.84, "men": 0.08, "unisex": 0.08},
        "platforms": ["pinterest", "instagram"],
        "spend": "mid",
        "region_skew": ["us", "australia", "uk"],
        "summary": "Free-spirited millennial women; earthy, festival prints.",
    },
    "mob wife": {
        "age_bracket": "25-34",
        "age_range": "24-40",
        "gender": "women",
        "gender_split": {"women": 0.9, "men": 0.04, "unisex": 0.06},
        "platforms": ["tiktok", "instagram"],
        "spend": "premium",
        "region_skew": ["us", "italy", "uk"],
        "summary": "Bold millennial women; glam, high-contrast statements.",
    },
    "office siren": {
        "age_bracket": "25-34",
        "age_range": "23-38",
        "gender": "women",
        "gender_split": {"women": 0.9, "men": 0.04, "unisex": 0.06},
        "platforms": ["tiktok", "instagram"],
        "spend": "premium",
        "region_skew": ["us", "uk", "france"],
        "summary": "Career-driven millennial women; sleek, sultry-corporate.",
    },
    "maximalist": {
        "age_bracket": "25-34",
        "age_range": "20-40",
        "gender": "women",
        "gender_split": {"women": 0.8, "men": 0.12, "unisex": 0.08},
        "platforms": ["instagram", "tiktok", "pinterest"],
        "spend": "mid",
        "region_skew": ["us", "uk", "brazil"],
        "summary": "Expressive women; loud, clashing, print-heavy designs.",
    },
    "gorpcore": {
        "age_bracket": "25-34",
        "age_range": "22-40",
        "gender": "unisex",
        "gender_split": {"women": 0.42, "men": 0.5, "unisex": 0.08},
        "platforms": ["instagram", "tiktok"],
        "spend": "premium",
        "region_skew": ["us", "japan", "germany", "uk"],
        "summary": "Outdoorsy millennials; technical/utilitarian graphics.",
    },
    "athleisure": {
        "age_bracket": "25-34",
        "age_range": "20-42",
        "gender": "unisex",
        "gender_split": {"women": 0.62, "men": 0.32, "unisex": 0.06},
        "platforms": ["instagram", "tiktok"],
        "spend": "mid",
        "region_skew": ["us", "uk", "australia", "canada"],
        "summary": "Active millennials; clean, motivational athletic prints.",
    },
}


def demographic_for(aesthetic: str | None) -> dict[str, Any]:
    """Return the demographic profile for an aesthetic (falls back to default)."""
    if not aesthetic:
        return dict(_DEFAULT)
    return dict(AESTHETIC_DEMOGRAPHICS.get(aesthetic.lower().strip(), _DEFAULT))


def age_distribution(age_bracket: str) -> list[dict[str, Any]]:
    """Spread a profile's primary age bracket into a peaked distribution."""
    try:
        center = AGE_BRACKETS.index(age_bracket)
    except ValueError:
        center = 1
    raw = {b: 0.5 ** abs(i - center) for i, b in enumerate(AGE_BRACKETS)}
    total = sum(raw.values()) or 1.0
    return [
        {"bracket": b, "weight_pct": round(100 * w / total, 1)} for b, w in raw.items()
    ]


def platform_weights(platforms: list[str]) -> list[dict[str, Any]]:
    """Rank a profile's platforms into descending reach percentages."""
    n = len(platforms)
    raw = {p: (n - i) for i, p in enumerate(platforms)}
    total = sum(raw.values()) or 1.0
    return [
        {"platform": p, "weight_pct": round(100 * w / total, 1)} for p, w in raw.items()
    ]


def gender_distribution(profile: dict[str, Any]) -> list[dict[str, Any]]:
    """Profile gender split as a percentage distribution."""
    split = profile.get("gender_split") or _DEFAULT["gender_split"]
    return [
        {"gender": g, "weight_pct": round(100 * share, 1)} for g, share in split.items()
    ]


def audience_sentence(aesthetic: str | None) -> str:
    """One-line, human target-audience description for an opportunity/product."""
    p = demographic_for(aesthetic)
    plats = ", ".join(p["platforms"][:2])
    lo, hi = SPEND_TIERS[p["spend"]]
    return (
        f"{p['summary']} Core age {p['age_range']}, {p['spend']} spend "
        f"(${lo}-${hi}), reachable on {plats}."
    )


def gender_from_text(text: str, aesthetic: str | None) -> str:
    """Infer the dominant target gender from signal text, then aesthetic."""
    low = f" {text.lower()} "
    if any(w in low for w in (" men ", " mens ", "menswear", " male ", " him ")):
        return "men"
    if any(w in low for w in (" unisex ", " genderless ", " everyone ")):
        return "unisex"
    return demographic_for(aesthetic)["gender"]


def age_bracket_from_text(text: str, aesthetic: str | None) -> str:
    """Infer the dominant age bracket from signal text, then aesthetic."""
    low = f" {text.lower()} "
    if any(w in low for w in (" teen ", " teens ", " gen alpha ", " school ")):
        return "13-17"
    if any(w in low for w in (" gen z ", " gen-z ", " college ", " uni ", " student ")):
        return "18-24"
    if any(w in low for w in (" millennial ", " mid 20s ", " late 20s ", " 30s ")):
        return "25-34"
    return demographic_for(aesthetic)["age_bracket"]
