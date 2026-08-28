"""Bundled, realistic sample signals so the engine runs fully offline.

These are hand-authored to span multiple aesthetics, colors, fabrics and
product types with varied engagement, so the trend + opportunity engines have
meaningful structure to detect. Each platform skews toward what it surfaces in
reality (Reddit = posts, Amazon/AliExpress = product listings, etc.).
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone


def _ago(days: float) -> datetime:
    return datetime.now(timezone.utc) - timedelta(days=days)


# (text, signal_type, days_ago, engagement_metrics, metadata)
REDDIT = [
    (
        "Butter yellow linen dress is everywhere this summer, coquette girls rejoice",
        "post",
        2,
        {"upvotes": 4200, "comments": 310},
        {"subreddit": "femalefashionadvice"},
    ),
    (
        "Found the perfect butter yellow midi dress for my old money summer wardrobe",
        "post",
        4,
        {"upvotes": 1800, "comments": 95},
        {"subreddit": "fashion"},
    ),
    (
        "Coquette bows and lace camisoles are taking over my closet",
        "post",
        1,
        {"upvotes": 5600, "comments": 420},
        {"subreddit": "femalefashionadvice"},
    ),
    (
        "Sage green linen set for an old money aesthetic on a budget",
        "post",
        6,
        {"upvotes": 980, "comments": 60},
        {"subreddit": "streetwear"},
    ),
    (
        "Are ballet flats with bows back? Seeing balletcore everywhere",
        "post",
        3,
        {"upvotes": 3100, "comments": 210},
        {"subreddit": "outfits"},
    ),
    (
        "Mocha brown leather tote bag — quiet luxury staple",
        "post",
        5,
        {"upvotes": 2200, "comments": 130},
        {"subreddit": "femalefashionadvice"},
    ),
    (
        "Y2K low rise cargo pants making a comeback in my city",
        "post",
        8,
        {"upvotes": 1500, "comments": 180},
        {"subreddit": "streetwear"},
    ),
    (
        "Cherry red mini skirt for tomato girl summer",
        "post",
        2,
        {"upvotes": 2700, "comments": 150},
        {"subreddit": "outfits"},
    ),
]

GOOGLE_TRENDS = [
    (
        "butter yellow dress",
        "search",
        1,
        {"search_volume": 90, "growth": 140},
        {"region": "US"},
    ),
    (
        "coquette aesthetic outfits",
        "search",
        1,
        {"search_volume": 85, "growth": 60},
        {"region": "US"},
    ),
    (
        "old money summer outfits",
        "search",
        2,
        {"search_volume": 70, "growth": 45},
        {"region": "US"},
    ),
    (
        "sage green linen dress",
        "search",
        3,
        {"search_volume": 55, "growth": 80},
        {"region": "US"},
    ),
    (
        "ballet flats bows",
        "search",
        2,
        {"search_volume": 60, "growth": 110},
        {"region": "US"},
    ),
    (
        "mocha brown bag",
        "search",
        4,
        {"search_volume": 40, "growth": 95},
        {"region": "US"},
    ),
    (
        "tomato girl summer",
        "search",
        1,
        {"search_volume": 50, "growth": 130},
        {"region": "US"},
    ),
]

PINTEREST = [
    (
        "Butter yellow linen dress outfit inspo coquette",
        "keyword",
        1,
        {"saves": 12000, "impressions": 450000},
        {"board": "summer"},
    ),
    (
        "Old money sage green linen set aesthetic",
        "keyword",
        2,
        {"saves": 8400, "impressions": 300000},
        {"board": "luxury"},
    ),
    (
        "Balletcore ballet flats bows soft girl",
        "keyword",
        2,
        {"saves": 9600, "impressions": 280000},
        {"board": "shoes"},
    ),
    (
        "Mocha mousse brown handbag quiet luxury",
        "keyword",
        3,
        {"saves": 6100, "impressions": 190000},
        {"board": "bags"},
    ),
    (
        "Cherry red mini skirt tomato girl",
        "keyword",
        1,
        {"saves": 7300, "impressions": 220000},
        {"board": "summer"},
    ),
]

FASHION_NEWS = [
    (
        "Why butter yellow is the unexpected color of the summer season",
        "post",
        3,
        {"shares": 1200},
        {"publication": "WhoWhatWear"},
    ),
    (
        "The quiet luxury movement and the rise of mocha brown leather accessories",
        "post",
        7,
        {"shares": 800},
        {"publication": "Vogue"},
    ),
    (
        "Coquette is not going anywhere: lace, bows and butter yellow dominate",
        "post",
        5,
        {"shares": 950},
        {"publication": "Refinery29"},
    ),
    (
        "Balletcore returns: ballet flats with bows are spring's it-shoe",
        "post",
        9,
        {"shares": 640},
        {"publication": "Fashionista"},
    ),
]

AMAZON = [
    (
        "Women's Butter Yellow Linen Midi Dress Summer Coquette Sundress",
        "product",
        2,
        {"reviews": 540, "rating": 4.6},
        {"price": 38.99, "brand": "ANRABESS", "category": "dress"},
    ),
    (
        "Sage Green Linen Two Piece Set Old Money Outfit",
        "product",
        3,
        {"reviews": 320, "rating": 4.4},
        {"price": 42.5, "brand": "PRETTYGARDEN", "category": "set"},
    ),
    (
        "Ballet Flats with Bow Mary Jane Soft Leather",
        "product",
        4,
        {"reviews": 880, "rating": 4.3},
        {"price": 33.0, "brand": "Dream Pairs", "category": "footwear"},
    ),
    (
        "Mocha Brown Leather Tote Bag Large Shoulder Bag",
        "product",
        5,
        {"reviews": 1500, "rating": 4.7},
        {"price": 49.99, "brand": "Montana West", "category": "accessory"},
    ),
    (
        "Cherry Red Satin Mini Skirt High Waisted",
        "product",
        2,
        {"reviews": 210, "rating": 4.2},
        {"price": 26.0, "brand": "SweatyRocks", "category": "bottom"},
    ),
    (
        "Cream Ribbed Knit Camisole Lace Trim Coquette Top",
        "product",
        1,
        {"reviews": 130, "rating": 4.5},
        {"price": 19.99, "brand": "Verdusa", "category": "top"},
    ),
]

ALIEXPRESS = [
    (
        "Butter Yellow Linen Dress Women Summer 2024 French Coquette Sundress",
        "product",
        1,
        {"orders": 3200},
        {"price": 14.2, "category": "dress"},
    ),
    (
        "Sage Green Linen Suit Set Two Piece Old Money Aesthetic",
        "product",
        2,
        {"orders": 1800},
        {"price": 16.5, "category": "set"},
    ),
    (
        "Bow Ballet Flats Women Mary Jane Shoes Soft Sole",
        "product",
        3,
        {"orders": 5400},
        {"price": 11.9, "category": "footwear"},
    ),
    (
        "Mocha Brown PU Leather Tote Bag Large Capacity",
        "product",
        4,
        {"orders": 2600},
        {"price": 9.8, "category": "accessory"},
    ),
    (
        "Lace Trim Camisole Crop Top Coquette Cream",
        "product",
        1,
        {"orders": 4100},
        {"price": 5.5, "category": "top"},
    ),
]

TIKTOK = [
    (
        "butter yellow dress haul coquette summer fit check #buttyellow #coquette",
        "post",
        1,
        {"views": 2400000, "likes": 410000, "shares": 22000},
        {"hashtags": ["coquette", "buttyellow"]},
    ),
    (
        "old money summer outfits sage green linen #oldmoney #quietluxury",
        "post",
        2,
        {"views": 1300000, "likes": 220000, "shares": 9000},
        {"hashtags": ["oldmoney"]},
    ),
    (
        "ballet flats with bows balletcore grwm #balletcore #balletflats",
        "post",
        2,
        {"views": 1800000, "likes": 300000, "shares": 15000},
        {"hashtags": ["balletcore"]},
    ),
    (
        "tomato girl summer cherry red skirt #tomatogirl #summerfashion",
        "post",
        1,
        {"views": 980000, "likes": 150000, "shares": 6000},
        {"hashtags": ["tomatogirl"]},
    ),
]

INSTAGRAM = [
    (
        "Butter yellow linen everything this season 🧈 #coquette #summerstyle",
        "post",
        1,
        {"likes": 88000, "comments": 1200},
        {"hashtags": ["coquette"]},
    ),
    (
        "Mocha brown leather bag is the only accessory I need 🤎 #quietluxury",
        "post",
        3,
        {"likes": 54000, "comments": 700},
        {"hashtags": ["quietluxury"]},
    ),
    (
        "Balletcore forever: bows on everything 🎀 #balletcore",
        "post",
        2,
        {"likes": 67000, "comments": 980},
        {"hashtags": ["balletcore"]},
    ),
]


def build(
    rows,
) -> list[dict]:
    out = []
    for text, stype, days, eng, meta in rows:
        out.append(
            {
                "signal_text": text,
                "signal_type": stype,
                "timestamp": _ago(days),
                "engagement_metrics": eng,
                "metadata": meta,
            }
        )
    return out
