"""Google News RSS collector — free, reliable, no API key.

Queries Google News' public RSS search endpoint for fashion-trend topics. This
broadens corroboration: a trend showing up here AND on social/marketplace is a
much stronger signal than one seen on a single platform.
"""

from __future__ import annotations

from bs4 import BeautifulSoup

from app.collectors.base import BaseCollector, RawSignalDict
from app.collectors.http import make_client
from app.collectors.sample_data import FASHION_NEWS, build

QUERIES = [
    "fashion trend",
    "viral fashion aesthetic",
    "tiktok fashion trend",
    "summer outfit trend",
    "streetwear drop",
]

_BASE = "https://news.google.com/rss/search"


class GoogleNewsCollector(BaseCollector):
    platform = "google_news"
    default_signal_type = "post"

    def collect(self) -> list[RawSignalDict]:
        signals: list[RawSignalDict] = []
        with make_client() as client:
            for query in QUERIES:
                resp = client.get(
                    _BASE,
                    params={"q": query, "hl": "en-US", "gl": "US", "ceid": "US:en"},
                )
                resp.raise_for_status()
                soup = BeautifulSoup(resp.text, "xml")
                for item in soup.find_all("item")[:15]:
                    title = (item.title.text if item.title else "").strip()
                    if not title:
                        continue
                    # Google News titles end with " - Publication"; keep the headline.
                    headline = title.rsplit(" - ", 1)[0]
                    signals.append(
                        self.make_signal(
                            signal_text=headline,
                            url=item.link.text if item.link else None,
                            metadata={"query": query, "source": "google_news"},
                        )
                    )
        if not signals:
            raise RuntimeError("google news returned no items")
        return signals

    def sample(self) -> list[RawSignalDict]:
        return [self.make_signal(**s) for s in build(FASHION_NEWS)]
