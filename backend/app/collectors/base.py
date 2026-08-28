"""Abstract collector contract (Phase 1).

Every collector is an independent unit that produces RAW SIGNALS as plain
dicts matching the raw signal schema. Network access is optional: when
``settings.enable_live_collectors`` is false (or a fetch fails), collectors
fall back to bundled sample signals so the whole pipeline is runnable offline.
"""

from __future__ import annotations

import abc
import time
from datetime import datetime, timezone
from typing import Any

from tenacity import retry, stop_after_attempt, wait_exponential

from app.config import settings
from app.utils.logging import get_logger
from app.utils.text import clean_text

RawSignalDict = dict[str, Any]

# Provenance values stamped onto every signal so downstream validation can tell
# REAL live data apart from bundled sample data.
PROVENANCE_LIVE = "live"
PROVENANCE_FALLBACK = "fallback"  # live failed, sample substituted (non-strict)
PROVENANCE_SAMPLE = "sample"  # live disabled, sample by design


class BaseCollector(abc.ABC):
    """Contract: collect() -> clean() -> list[raw_signal dict]."""

    platform: str = "unknown"
    #: signal_type emitted by this collector (keyword/product/post/search)
    default_signal_type: str = "post"

    def __init__(self) -> None:
        self.log = get_logger(f"collector.{self.platform}")
        #: populated by run(); a structured report of the last execution.
        self.last_run: dict[str, Any] = {}

    # ------------------------------------------------------------------ #
    # Public API
    # ------------------------------------------------------------------ #
    def run(self) -> list[RawSignalDict]:
        """Top-level entry: collect, then clean.

        Never raises. Records a structured ``last_run`` report and stamps each
        signal with its provenance (live / fallback / sample). In ``strict_live``
        mode a failed live fetch returns NOTHING rather than silently swapping in
        sample data.
        """
        started = time.perf_counter()
        provenance = PROVENANCE_LIVE
        error: str | None = None

        if not settings.enable_live_collectors:
            self.log.info("live collectors disabled — using sample signals")
            raw = self.sample()
            provenance = PROVENANCE_SAMPLE
        else:
            try:
                raw = self._collect_with_retry()
                provenance = PROVENANCE_LIVE
            except Exception as exc:  # noqa: BLE001 — collectors must be resilient
                error = f"{type(exc).__name__}: {exc}"
                if settings.strict_live:
                    self.log.error(
                        "live collection failed (%s) — STRICT, no fallback", error
                    )
                    raw = []
                    provenance = PROVENANCE_FALLBACK
                else:
                    self.log.warning(
                        "live collection failed (%s) — falling back to samples", error
                    )
                    raw = self.sample()
                    provenance = PROVENANCE_FALLBACK

        cleaned = self.clean(raw)
        for item in cleaned:
            item.setdefault("metadata", {})["_provenance"] = provenance

        self.last_run = {
            "platform": self.platform,
            "provenance": provenance,
            "live": provenance == PROVENANCE_LIVE,
            "count": len(cleaned),
            "ok": provenance != PROVENANCE_FALLBACK or bool(cleaned),
            "error": error,
            "duration_ms": round((time.perf_counter() - started) * 1000, 1),
            "ran_at": datetime.now(timezone.utc).isoformat(),
        }
        self.log.info("produced %d raw signals (%s)", len(cleaned), provenance)
        return cleaned

    def _collect_with_retry(self) -> list[RawSignalDict]:
        @retry(
            stop=stop_after_attempt(settings.http_max_retries),
            wait=wait_exponential(multiplier=1, min=1, max=10),
            reraise=True,
        )
        def _attempt() -> list[RawSignalDict]:
            return self.collect()

        return _attempt()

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
            cleaned.append(
                self.make_signal(
                    signal_text=text,
                    signal_type=item.get("signal_type", self.default_signal_type),
                    url=item.get("url"),
                    engagement_metrics=item.get("engagement_metrics", {}),
                    metadata=item.get("metadata", {}),
                    timestamp=item.get("timestamp"),
                )
            )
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
