"""Text normalization helpers shared across the pipeline."""

from __future__ import annotations

import hashlib
import re
from typing import Iterable

# ---------------------------------------------------------------------------
# Controlled fashion vocabularies. These power the heuristic normalizer and the
# offline (no-API-key) attribute extractor. They are intentionally extendable.
# ---------------------------------------------------------------------------

COLORS = {
    "butter yellow",
    "buttery yellow",
    "lemon",
    "sage green",
    "sage",
    "olive",
    "chocolate brown",
    "mocha",
    "espresso",
    "cherry red",
    "burgundy",
    "maroon",
    "baby pink",
    "blush",
    "hot pink",
    "fuchsia",
    "lavender",
    "lilac",
    "periwinkle",
    "navy",
    "cobalt",
    "powder blue",
    "sky blue",
    "teal",
    "emerald",
    "forest green",
    "cream",
    "ivory",
    "ecru",
    "beige",
    "tan",
    "camel",
    "charcoal",
    "slate",
    "black",
    "white",
    "grey",
    "gray",
    "red",
    "blue",
    "green",
    "yellow",
    "pink",
    "purple",
    "orange",
    "brown",
    "gold",
    "silver",
    "metallic",
    "rust",
    "terracotta",
}

FABRICS = {
    "linen",
    "cotton",
    "denim",
    "silk",
    "satin",
    "velvet",
    "cashmere",
    "wool",
    "leather",
    "faux leather",
    "suede",
    "knit",
    "ribbed knit",
    "crochet",
    "lace",
    "tweed",
    "corduroy",
    "chiffon",
    "organza",
    "mesh",
    "tulle",
    "jersey",
    "polyester",
    "nylon",
    "fleece",
    "fleece",
    "terry",
    "boucle",
    "spandex",
}

PATTERNS = {
    "floral",
    "polka dot",
    "stripe",
    "striped",
    "plaid",
    "gingham",
    "checkered",
    "animal print",
    "leopard",
    "zebra",
    "snake print",
    "paisley",
    "tie dye",
    "color block",
    "houndstooth",
    "abstract",
    "geometric",
    "solid",
    "ditsy floral",
}

# Product type -> high level category mapping
PRODUCT_CATEGORY = {
    # tops
    "top": "top",
    "blouse": "top",
    "shirt": "top",
    "tee": "top",
    "t-shirt": "top",
    "tank": "top",
    "camisole": "top",
    "cami": "top",
    "crop top": "top",
    "sweater": "top",
    "hoodie": "top",
    "cardigan": "top",
    "vest": "top",
    "corset": "top",
    "bodysuit": "top",
    "tube top": "top",
    # bottoms
    "jeans": "bottom",
    "trousers": "bottom",
    "pants": "bottom",
    "shorts": "bottom",
    "skirt": "bottom",
    "mini skirt": "bottom",
    "maxi skirt": "bottom",
    "cargo pants": "bottom",
    "leggings": "bottom",
    "joggers": "bottom",
    # dresses / one-piece
    "dress": "dress",
    "midi dress": "dress",
    "maxi dress": "dress",
    "mini dress": "dress",
    "slip dress": "dress",
    "jumpsuit": "dress",
    "romper": "dress",
    "gown": "dress",
    # outerwear
    "jacket": "outerwear",
    "blazer": "outerwear",
    "coat": "outerwear",
    "trench coat": "outerwear",
    "puffer": "outerwear",
    "bomber": "outerwear",
    # footwear
    "shoes": "footwear",
    "boots": "footwear",
    "heels": "footwear",
    "sneakers": "footwear",
    "flats": "footwear",
    "loafers": "footwear",
    "ballet flats": "footwear",
    "mary janes": "footwear",
    "sandals": "footwear",
    # accessories
    "bag": "accessory",
    "handbag": "accessory",
    "tote": "accessory",
    "purse": "accessory",
    "belt": "accessory",
    "scarf": "accessory",
    "hat": "accessory",
    "sunglasses": "accessory",
    "jewelry": "accessory",
    "necklace": "accessory",
    "earrings": "accessory",
    "bow": "accessory",
    "bows": "accessory",
    "headband": "accessory",
}

AESTHETICS = {
    "coquette",
    "old money",
    "quiet luxury",
    "y2k",
    "boho",
    "bohemian",
    "cottagecore",
    "balletcore",
    "mob wife",
    "clean girl",
    "dark academia",
    "light academia",
    "grunge",
    "preppy",
    "streetwear",
    "minimalist",
    "maximalist",
    "gorpcore",
    "indie sleaze",
    "barbiecore",
    "tomato girl",
    "office siren",
    "downtown",
    "athleisure",
    "fairycore",
    "whimsigoth",
}

STYLE_DESCRIPTORS = {
    "oversized",
    "fitted",
    "tailored",
    "relaxed",
    "cropped",
    "high waisted",
    "high-waisted",
    "low rise",
    "bodycon",
    "flowy",
    "structured",
    "draped",
    "asymmetric",
    "ruched",
    "pleated",
    "wrap",
    "a-line",
    "bias cut",
}

_STOPWORDS = {
    "the",
    "a",
    "an",
    "and",
    "or",
    "of",
    "to",
    "in",
    "on",
    "for",
    "with",
    "this",
    "that",
    "is",
    "are",
    "my",
    "your",
    "i",
    "you",
    "it",
    "so",
    "very",
}


def clean_text(text: str | None) -> str:
    if not text:
        return ""
    text = re.sub(r"http\S+", " ", text)
    text = re.sub(r"[#@](\w+)", r"\1", text)  # keep hashtag/mention words
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def content_hash(text: str) -> str:
    norm = re.sub(r"[^a-z0-9 ]", "", clean_text(text).lower())
    norm = " ".join(sorted(set(norm.split())))
    return hashlib.sha1(norm.encode("utf-8")).hexdigest()


def _find_terms(text: str, vocabulary: Iterable[str]) -> list[str]:
    low = f" {text.lower()} "
    found = []
    for term in vocabulary:
        if (
            f" {term} " in low
            or low.strip().startswith(term + " ")
            or low.strip().endswith(" " + term)
        ):
            found.append(term)
    # prefer longer / more specific matches, drop substrings of other matches
    found.sort(key=len, reverse=True)
    deduped: list[str] = []
    for term in found:
        if not any(term != other and term in other for other in deduped):
            deduped.append(term)
    return deduped


def extract_colors(text: str) -> list[str]:
    return _find_terms(text, COLORS)


def extract_fabrics(text: str) -> list[str]:
    return _find_terms(text, FABRICS)


def extract_patterns(text: str) -> list[str]:
    return _find_terms(text, PATTERNS)


def extract_aesthetics(text: str) -> list[str]:
    return _find_terms(text, AESTHETICS)


def extract_product_types(text: str) -> list[str]:
    return _find_terms(text, PRODUCT_CATEGORY.keys())


def category_for_product(product_type: str | None) -> str:
    if not product_type:
        return "unknown"
    return PRODUCT_CATEGORY.get(product_type.lower(), "unknown")


def extract_keywords(text: str, limit: int = 12) -> list[str]:
    text = clean_text(text).lower()
    tokens = re.findall(r"[a-z][a-z\-]{2,}", text)
    seen: list[str] = []
    for tok in tokens:
        if tok in _STOPWORDS or tok in seen:
            continue
        seen.append(tok)
        if len(seen) >= limit:
            break
    return seen
