"""Fashion news collector — RSS/HTML headline scraping (compliant, headlines only)."""

from __future__ import annotations

import httpx
from bs4 import BeautifulSoup

from app.collectors.base import BaseCollector, RawSignalDict
from app.collectors.http import make_client
from app.collectors.sample_data import FASHION_NEWS, build

# Public RSS feeds — headlines + summaries only.
FEEDS = {
    "WhoWhatWear": "https://www.whowhatwear.com/rss",
    "Fashionista": "https://fashionista.com/.rss/full/",
    "Refinery29": "https://www.refinery29.com/fashion/rss.xml",
    "Vogue": "https://www.vogue.com/feed/rss",
    "Harpers Bazaar": "https://www.harpersbazaar.com/rss/fashion.xml/",
    "Elle": "https://www.elle.com/rss/fashion.xml/",
    "HighSnobiety": "https://www.highsnobiety.com/feed/",
}


class FashionNewsCollector(BaseCollector):
    platform = "fashion_news"
    default_signal_type = "post"

    def collect(self) -> list[RawSignalDict]:
        signals: list[RawSignalDict] = []
        with make_client() as client:
            for publication, feed_url in FEEDS.items():
                try:
                    resp = client.get(feed_url)
                    resp.raise_for_status()
                except httpx.HTTPError:
                    continue
                soup = BeautifulSoup(resp.text, "xml")
                for item in soup.find_all("item")[:25]:
                    title = (item.title.text if item.title else "").strip()
                    if not title:
                        continue
                    link = item.link.text if item.link else None
                    signals.append(
                        self.make_signal(
                            signal_text=title,
                            url=link,
                            metadata={"publication": publication},
                        )
                    )
        if not signals:
            raise RuntimeError("no news headlines fetched")
        return signals

    def sample(self) -> list[RawSignalDict]:
        return [self.make_signal(**s) for s in build(FASHION_NEWS)]
