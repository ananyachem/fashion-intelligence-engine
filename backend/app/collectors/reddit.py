"""Reddit collector — uses public JSON endpoints (no auth, polite UA)."""
from __future__ import annotations

import httpx

from app.collectors.base import BaseCollector, RawSignalDict
from app.collectors.sample_data import REDDIT, build
from app.config import settings

SUBREDDITS = ["fashion", "streetwear", "outfits", "femalefashionadvice"]


class RedditCollector(BaseCollector):
    platform = "reddit"
    default_signal_type = "post"

    def collect(self) -> list[RawSignalDict]:
        signals: list[RawSignalDict] = []
        headers = {"User-Agent": settings.reddit_user_agent}
        with httpx.Client(timeout=15, headers=headers) as client:
            for sub in SUBREDDITS:
                url = f"https://www.reddit.com/r/{sub}/top.json?t=week&limit=25"
                resp = client.get(url)
                resp.raise_for_status()
                for child in resp.json().get("data", {}).get("children", []):
                    d = child.get("data", {})
                    title = d.get("title", "")
                    if not title:
                        continue
                    signals.append(self.make_signal(
                        signal_text=title,
                        url=f"https://reddit.com{d.get('permalink', '')}",
                        engagement_metrics={
                            "upvotes": d.get("ups", 0),
                            "comments": d.get("num_comments", 0),
                        },
                        metadata={"subreddit": sub},
                        timestamp=d.get("created_utc"),
                    ))
        if not signals:
            raise RuntimeError("reddit returned no posts")
        return signals

    def sample(self) -> list[RawSignalDict]:
        return [self.make_signal(**s) for s in build(REDDIT)]
