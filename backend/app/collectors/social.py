"""Social + visual-discovery collectors: Pinterest, TikTok, Instagram.

TikTok and Instagram are placeholder architectures per spec — they define the
contract and emit sample signals. Wire them to the official Content / Display
APIs (or a compliant partner provider) in ``collect()``.
"""
from __future__ import annotations

from app.collectors.base import BaseCollector, RawSignalDict
from app.collectors.sample_data import INSTAGRAM, PINTEREST, TIKTOK, build


class PinterestTrendsCollector(BaseCollector):
    platform = "pinterest"
    default_signal_type = "keyword"

    def collect(self) -> list[RawSignalDict]:
        # Integration point: Pinterest Trends API / Pinterest API v5.
        raise NotImplementedError("configure Pinterest API token to enable live mode")

    def sample(self) -> list[RawSignalDict]:
        return [self.make_signal(**s) for s in build(PINTEREST)]


class TikTokCollector(BaseCollector):
    platform = "tiktok"
    default_signal_type = "post"

    def collect(self) -> list[RawSignalDict]:
        # Integration point: TikTok Research API / Creative Center trends.
        raise NotImplementedError("TikTok collector is a placeholder architecture")

    def sample(self) -> list[RawSignalDict]:
        return [self.make_signal(**s) for s in build(TIKTOK)]


class InstagramCollector(BaseCollector):
    platform = "instagram"
    default_signal_type = "post"

    def collect(self) -> list[RawSignalDict]:
        # Integration point: Instagram Graph API (hashtag search).
        raise NotImplementedError("Instagram collector is a placeholder architecture")

    def sample(self) -> list[RawSignalDict]:
        return [self.make_signal(**s) for s in build(INSTAGRAM)]
