"""Google Trends collector via pytrends (unofficial)."""

from __future__ import annotations

from app.collectors.base import BaseCollector, RawSignalDict
from app.collectors.sample_data import GOOGLE_TRENDS, build

SEED_TERMS = [
    "coquette outfit",
    "old money aesthetic",
    "butter yellow dress",
    "balletcore",
    "quiet luxury",
    "tomato girl",
]


class GoogleTrendsCollector(BaseCollector):
    platform = "google_trends"
    default_signal_type = "search"

    def collect(self) -> list[RawSignalDict]:
        from pytrends.request import TrendReq  # imported lazily; heavy + optional

        pytrends = TrendReq(hl="en-US", tz=360)
        signals: list[RawSignalDict] = []
        # Batch in groups of 5 (pytrends limit)
        for i in range(0, len(SEED_TERMS), 5):
            batch = SEED_TERMS[i : i + 5]
            pytrends.build_payload(batch, timeframe="today 3-m")
            df = pytrends.interest_over_time()
            if df.empty:
                continue
            for term in batch:
                if term not in df:
                    continue
                series = df[term]
                latest = float(series.iloc[-1])
                baseline = float(series.iloc[: max(1, len(series) // 2)].mean()) or 1.0
                growth = round((latest - baseline) / baseline * 100, 1)
                signals.append(
                    self.make_signal(
                        signal_text=term,
                        engagement_metrics={"search_volume": latest, "growth": growth},
                        metadata={"region": "US"},
                    )
                )
        if not signals:
            raise RuntimeError("pytrends returned no data")
        return signals

    def sample(self) -> list[RawSignalDict]:
        return [self.make_signal(**s) for s in build(GOOGLE_TRENDS)]
