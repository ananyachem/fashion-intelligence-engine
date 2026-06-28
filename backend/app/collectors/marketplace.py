"""Marketplace collectors: Amazon Fashion + AliExpress.

Live scraping of these marketplaces requires compliant, authenticated access
(official APIs / partner feeds / Playwright with rate-limiting). The live
``collect()`` paths are intentionally left as integration points that raise so
the resilient base falls back to representative sample listings. Swap in an
official Product Advertising API / dropship feed client here.
"""
from __future__ import annotations

from app.collectors.base import BaseCollector, RawSignalDict
from app.collectors.sample_data import ALIEXPRESS, AMAZON, build


class AmazonFashionCollector(BaseCollector):
    platform = "amazon"
    default_signal_type = "product"

    def collect(self) -> list[RawSignalDict]:
        # Integration point: Amazon Product Advertising API (PA-API 5.0).
        raise NotImplementedError("configure Amazon PA-API credentials to enable live mode")

    def sample(self) -> list[RawSignalDict]:
        return [self.make_signal(**s) for s in build(AMAZON)]


class AliExpressCollector(BaseCollector):
    platform = "aliexpress"
    default_signal_type = "product"

    def collect(self) -> list[RawSignalDict]:
        # Integration point: AliExpress Affiliate / Dropshipping open API.
        raise NotImplementedError("configure AliExpress open API credentials to enable live mode")

    def sample(self) -> list[RawSignalDict]:
        return [self.make_signal(**s) for s in build(ALIEXPRESS)]
