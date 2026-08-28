"""Shared HTTP client helpers for collectors.

Rotates a small pool of realistic browser user-agents and applies consistent
timeouts / redirect handling so scraping is more resilient and less likely to
be blocked. Centralising this means every collector benefits from one fix.
"""

from __future__ import annotations

import random

import httpx

from app.config import settings


def random_user_agent() -> str:
    agents = settings.user_agent_list
    return random.choice(agents) if agents else "fashion-intelligence-engine/1.0"


def make_client(
    *,
    timeout: float | None = None,
    follow_redirects: bool = True,
    extra_headers: dict[str, str] | None = None,
) -> httpx.Client:
    """Build a configured httpx client with a rotated UA + sane defaults."""
    headers = {
        "User-Agent": random_user_agent(),
        "Accept-Language": "en-US,en;q=0.9",
    }
    if extra_headers:
        headers.update(extra_headers)
    return httpx.Client(
        timeout=timeout or settings.http_timeout,
        headers=headers,
        follow_redirects=follow_redirects,
    )
