"""Free, public web-search helpers for live-data collectors.

These helpers use public search pages (for example Bing search results) as a
free fallback source when a dedicated API is not available. They are intended
for lightweight, non-authenticated ingestion and should be rate-limited.
"""

from __future__ import annotations

from typing import Any

from bs4 import BeautifulSoup

from app.collectors.http import make_client


def parse_bing_results(html: str) -> list[dict[str, Any]]:
    """Parse Bing result cards from the public HTML search page."""
    soup = BeautifulSoup(html, "html.parser")
    results: list[dict[str, Any]] = []
    for card in soup.select("li.b_algo"):
        link = card.select_one("h2 a")
        if not link:
            continue
        title = link.get_text(" ", strip=True)
        url = link.get("href", "")
        if title and url:
            results.append({"title": title, "url": url})
    return results


def fetch_bing_results(query: str, limit: int = 10) -> list[dict[str, Any]]:
    """Fetch public Bing search results for a query (UA-rotated, resilient)."""
    with make_client() as client:
        resp = client.get(
            "https://www.bing.com/search", params={"q": query, "count": limit * 2}
        )
        resp.raise_for_status()
        parsed = parse_bing_results(resp.text)
    if not parsed:
        raise RuntimeError(f"bing returned no results for {query!r}")
    return parsed[:limit]
