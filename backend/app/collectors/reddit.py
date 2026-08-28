"""Reddit collector.

Prefers the **authenticated OAuth API** (oauth.reddit.com) which is reliable and
rate-limit-friendly. Reddit's old public ``.json`` endpoints now return 403 for
datacenter IPs, so OAuth is required for production. Falls back to the public
JSON endpoint when no credentials are configured (best-effort, may 403).
"""

from __future__ import annotations

import httpx

from app.collectors.base import BaseCollector, RawSignalDict
from app.collectors.http import make_client
from app.collectors.sample_data import REDDIT, build
from app.config import settings

SUBREDDITS = [
    "fashion",
    "streetwear",
    "outfits",
    "femalefashionadvice",
    "malefashionadvice",
    "findfashion",
    "fashionreps",
    "DesignerReps",
]

_TOKEN_URL = "https://www.reddit.com/api/v1/access_token"


class RedditCollector(BaseCollector):
    platform = "reddit"
    default_signal_type = "post"

    def collect(self) -> list[RawSignalDict]:
        if settings.reddit_oauth_ready:
            return self._collect_oauth()
        return self._collect_public()

    # ------------------------------------------------------------------ #
    # OAuth (production path)
    # ------------------------------------------------------------------ #
    def _access_token(self) -> str:
        auth = httpx.BasicAuth(settings.reddit_client_id, settings.reddit_client_secret)
        headers = {"User-Agent": settings.reddit_user_agent}
        # Password grant for script apps; client_credentials for app-only access.
        if settings.reddit_username and settings.reddit_password:
            data = {
                "grant_type": "password",
                "username": settings.reddit_username,
                "password": settings.reddit_password,
            }
        else:
            data = {"grant_type": "client_credentials"}
        with httpx.Client(timeout=settings.http_timeout, headers=headers) as client:
            resp = client.post(_TOKEN_URL, data=data, auth=auth)
            resp.raise_for_status()
            token = resp.json().get("access_token")
        if not token:
            raise RuntimeError("reddit oauth returned no access_token")
        return token

    def _collect_oauth(self) -> list[RawSignalDict]:
        token = self._access_token()
        headers = {
            "Authorization": f"Bearer {token}",
            "User-Agent": settings.reddit_user_agent,
        }
        signals: list[RawSignalDict] = []
        with httpx.Client(timeout=settings.http_timeout, headers=headers) as client:
            for sub in SUBREDDITS:
                url = f"https://oauth.reddit.com/r/{sub}/top"
                resp = client.get(url, params={"t": "week", "limit": 25})
                resp.raise_for_status()
                signals.extend(self._parse_listing(resp.json(), sub))
        if not signals:
            raise RuntimeError("reddit oauth returned no posts")
        return signals

    # ------------------------------------------------------------------ #
    # Public JSON (best-effort fallback)
    # ------------------------------------------------------------------ #
    def _collect_public(self) -> list[RawSignalDict]:
        signals: list[RawSignalDict] = []
        with make_client(
            extra_headers={"User-Agent": settings.reddit_user_agent}
        ) as client:
            for sub in SUBREDDITS:
                url = f"https://www.reddit.com/r/{sub}/top.json"
                resp = client.get(url, params={"t": "week", "limit": 25})
                resp.raise_for_status()
                signals.extend(self._parse_listing(resp.json(), sub))
        if not signals:
            raise RuntimeError("reddit public json returned no posts")
        return signals

    def _parse_listing(self, payload: dict, sub: str) -> list[RawSignalDict]:
        out: list[RawSignalDict] = []
        for child in payload.get("data", {}).get("children", []):
            d = child.get("data", {})
            title = d.get("title", "")
            if not title:
                continue
            out.append(
                self.make_signal(
                    signal_text=title,
                    url=f"https://reddit.com{d.get('permalink', '')}",
                    engagement_metrics={
                        "upvotes": d.get("ups", 0),
                        "comments": d.get("num_comments", 0),
                    },
                    metadata={"subreddit": sub},
                    timestamp=d.get("created_utc"),
                )
            )
        return out

    def sample(self) -> list[RawSignalDict]:
        return [self.make_signal(**s) for s in build(REDDIT)]
