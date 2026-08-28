"""Social + visual-discovery collectors using free public web search.

These collectors now use public search pages instead of placeholder errors so
live ingestion can proceed without paid APIs.
"""

from __future__ import annotations

from app.collectors.base import BaseCollector, RawSignalDict
from app.collectors.free_web import fetch_bing_results
from app.collectors.sample_data import INSTAGRAM, PINTEREST, TIKTOK, build


class PinterestTrendsCollector(BaseCollector):
    platform = "pinterest"
    default_signal_type = "keyword"

    def collect(self) -> list[RawSignalDict]:
        results = fetch_bing_results("pinterest fashion trend", limit=8)
        return [
            self.make_signal(
                signal_text=item["title"],
                url=item["url"],
                metadata={"source": "bing_search"},
            )
            for item in results
        ]

    def sample(self) -> list[RawSignalDict]:
        return [self.make_signal(**s) for s in build(PINTEREST)]


class TikTokCollector(BaseCollector):
    platform = "tiktok"
    default_signal_type = "post"

    def collect(self) -> list[RawSignalDict]:
        results = fetch_bing_results("tiktok fashion trend", limit=8)
        return [
            self.make_signal(
                signal_text=item["title"],
                url=item["url"],
                metadata={"source": "bing_search"},
            )
            for item in results
        ]

    def sample(self) -> list[RawSignalDict]:
        return [self.make_signal(**s) for s in build(TIKTOK)]


class InstagramCollector(BaseCollector):
    platform = "instagram"
    default_signal_type = "post"

    def collect(self) -> list[RawSignalDict]:
        results = fetch_bing_results("instagram fashion trend", limit=8)
        return [
            self.make_signal(
                signal_text=item["title"],
                url=item["url"],
                metadata={"source": "bing_search"},
            )
            for item in results
        ]

    def sample(self) -> list[RawSignalDict]:
        return [self.make_signal(**s) for s in build(INSTAGRAM)]
