"""Abstract collector contract (Phase 1).

Every collector is an independent unit that produces RAW SIGNALS as plain
dicts matching the raw signal schema. Network access is optional: when
``settings.enable_live_collectors`` is false (or a fetch fails), collectors
fall back to bundled sample signals so the whole pipeline is runnable offline.
"""
from __future__ import annotations

import abc
from datetime import datetime, timezone
from typing import Any

from tenacity import retry, stop_after_attempt, wait_exponential

from app.config import settings
from app.utils.logging import get_logger
from app.utils.text import clean_text

RawSignalDict = dict[str, Any]


class BaseCollector(abc.ABC):
    """Contract: collect() -> clean() -> list[raw_signal dict]."""

    platform: str = "unknown"
    #: signal_type emitted by this collector (keyword/product/post/search)
    default_signal_type: str = "post"

    def __init__(self) -> None:
        self.log = get_logger(f"collector.{self.platform}")

    # ------------------------------------------------------------------ #
    # Public API
    # ------------------------------------------------------------------ #
    def run(self) -> list[RawSignalDict]:
        """Top-level entry: collect, then clean. Never raises — logs + falls back."""
        try:
            if settings.enable_live_collectors:
                raw = self._collect_with_retry()
            else:
                self.log.info("live collectors disabled — using sample signals")
                raw = self.sample()
        except Exception as exc:  # noqa: BLE001 — collectors must be resilient
            self.log.warning("live collection failed (%s) — falling back to samples", exc)
            raw = self.sample()
        cleaned = self.clean(raw)
        self.log.info("produced %d raw signals", len(cleaned))
        return cleaned

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=10))
    def _collect_with_retry(self) -> list[RawSignalDict]:
        return self.collect()

    # ------------------------------------------------------------------ #
    # To implement
    # ------------------------------------------------------------------ #
    @abc.abstractmethod
    def collect(self) -> list[RawSignalDict]:
        """Fetch live signals. Raise on failure to trigger retry/fallback."""

    @abc.abstractmethod
    def sample(self) -> list[RawSignalDict]:
        """Return deterministic sample signals (offline mode)."""

    # ------------------------------------------------------------------ #
    # Shared helpers
    # ------------------------------------------------------------------ #
    def clean(self, raw: list[RawSignalDict]) -> list[RawSignalDict]:
        cleaned: list[RawSignalDict] = []
        for item in raw:
            text = clean_text(item.get("signal_text", ""))
            if not text:
                continue
            cleaned.append(self.make_signal(
                signal_text=text,
                signal_type=item.get("signal_type", self.default_signal_type),
                url=item.get("url"),
                engagement_metrics=item.get("engagement_metrics", {}),
                metadata=item.get("metadata", {}),
                timestamp=item.get("timestamp"),
            ))
        return cleaned

    def make_signal(
        self,
        signal_text: str,
        signal_type: str | None = None,
        url: str | None = None,
        engagement_metrics: dict | None = None,
        metadata: dict | None = None,
        timestamp: datetime | str | None = None,
    ) -> RawSignalDict:
        return {
            "platform": self.platform,
            "signal_text": signal_text,
            "signal_type": signal_type or self.default_signal_type,
            "timestamp": self._coerce_ts(timestamp),
            "url": url,
            "engagement_metrics": engagement_metrics or {},
            "metadata": metadata or {},
        }

    @staticmethod
    def _coerce_ts(ts: datetime | str | None) -> datetime:
        if isinstance(ts, datetime):
            return ts
        if isinstance(ts, (int, float)):
            return datetime.fromtimestamp(ts, tz=timezone.utc)
        if isinstance(ts, str):
            try:
                return datetime.fromisoformat(ts)
            except ValueError:
                pass
        return datetime.now(timezone.utc)
