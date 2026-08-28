"""Marketplace collectors using free public web search.

These collectors now use public search results to produce live-style signals
without requiring a paid vendor API.
"""

from __future__ import annotations

from app.collectors.base import BaseCollector, RawSignalDict
from app.collectors.free_web import fetch_bing_results
from app.collectors.sample_data import ALIEXPRESS, AMAZON, build


class AmazonFashionCollector(BaseCollector):
    platform = "amazon"
    default_signal_type = "product"

    def collect(self) -> list[RawSignalDict]:
        results = fetch_bing_results("amazon fashion trend", limit=8)
        return [
            self.make_signal(
                signal_text=item["title"],
                url=item["url"],
                metadata={"source": "bing_search"},
            )
            for item in results
        ]

    def sample(self) -> list[RawSignalDict]:
        return [self.make_signal(**s) for s in build(AMAZON)]


class AliExpressCollector(BaseCollector):
    platform = "aliexpress"
    default_signal_type = "product"

    def collect(self) -> list[RawSignalDict]:
        results = fetch_bing_results("aliexpress fashion trend", limit=8)
        return [
            self.make_signal(
                signal_text=item["title"],
                url=item["url"],
                metadata={"source": "bing_search"},
            )
            for item in results
        ]

    def sample(self) -> list[RawSignalDict]:
        return [self.make_signal(**s) for s in build(ALIEXPRESS)]
