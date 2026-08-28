"""Registry of all collectors — single place to add new data sources."""

from __future__ import annotations

from app.collectors.base import BaseCollector
from app.collectors.google_news import GoogleNewsCollector
from app.collectors.google_trends import GoogleTrendsCollector
from app.collectors.marketplace import AliExpressCollector, AmazonFashionCollector
from app.collectors.news import FashionNewsCollector
from app.collectors.reddit import RedditCollector
from app.collectors.social import (
    InstagramCollector,
    PinterestTrendsCollector,
    TikTokCollector,
)

# Order roughly mirrors signal richness; add new collectors here only.
COLLECTOR_CLASSES: list[type[BaseCollector]] = [
    GoogleTrendsCollector,
    PinterestTrendsCollector,
    RedditCollector,
    FashionNewsCollector,
    GoogleNewsCollector,
    AmazonFashionCollector,
    AliExpressCollector,
    TikTokCollector,
    InstagramCollector,
]


def all_collectors() -> list[BaseCollector]:
    return [cls() for cls in COLLECTOR_CLASSES]


def get_collector(platform: str) -> BaseCollector | None:
    for cls in COLLECTOR_CLASSES:
        if cls.platform == platform:
            return cls()
    return None


def available_platforms() -> list[str]:
    return [cls.platform for cls in COLLECTOR_CLASSES]
