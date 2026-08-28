"use client";

import { PageHeader, PageState } from "@/components/page-state";
import { Badge, Card, CardContent } from "@/components/ui/card";
import { api } from "@/lib/api";
import { useApi } from "@/lib/use-api";
import { pct, STAGE_STYLES } from "@/lib/utils";
import { useState } from "react";

const LEVELS = ["all", "cluster", "product", "color", "fabric", "aesthetic", "style"];

export default function TrendsPage() {
  const [level, setLevel] = useState("all");
  const { data, loading, error } = useApi(
    () => api.trends(level === "all" ? "?limit=100" : `?level=${level}&limit=100`),
    [level]
  );

  return (
    <div>
      <PageHeader
        title="Trends"
        subtitle="Velocity, growth and novelty per concept across the knowledge graph. All percentages are relative to the current dataset (0-100% = lowest to highest within dataset)."
      />
      <div className="mb-4 flex flex-wrap gap-1.5">
        {LEVELS.map((l) => (
          <button
            key={l}
            onClick={() => setLevel(l)}
            className={`rounded-full border px-3 py-1 text-xs capitalize ${
              level === l ? "border-ink bg-ink text-white" : "border-line bg-white text-muted hover:text-ink"
            }`}
          >
            {l}
          </button>
        ))}
      </div>

      {(loading || error) && <PageState loading={loading} error={error} />}
      {!loading && !error && (
        <div className="grid grid-cols-1 gap-3 md:grid-cols-2 xl:grid-cols-3">
          {data!.map((t) => (
            <Card key={t.id}>
              <CardContent className="pt-4">
                <div className="flex items-start justify-between gap-2">
                  <div>
                    <div className="font-medium capitalize">{t.label}</div>
                    <div className="text-xs uppercase tracking-wide text-muted">{t.level}</div>
                  </div>
                  <Badge className={STAGE_STYLES[t.trend_stage] ?? ""}>{t.trend_stage}</Badge>
                </div>
                <div className="mt-3 flex items-center gap-2">
                  <div className="h-1.5 flex-1 overflow-hidden rounded-full bg-line">
                    <div className="h-full rounded-full bg-ink" style={{ width: pct(t.trend_score) }} />
                  </div>
                  <span className="text-sm font-semibold tabular-nums">{t.trend_score.toFixed(2)}</span>
                </div>
                <div className="mt-3 grid grid-cols-3 gap-2 text-center text-xs">
                  <Metric label="Growth" value={pct(t.growth_rate)} help="Signal velocity growth vs. previous week (relative to max in dataset)" />
                  <Metric label="Engagement" value={pct(t.engagement_velocity)} help="Recent engagement avg relative to max in dataset" />
                  <Metric label="Novelty" value={pct(t.novelty_score)} help="% of signals that are recent (<7 days old)" />
                </div>
              </CardContent>
            </Card>
          ))}
        </div>
      )}
    </div>
  );
}

function Metric({ label, value, help }: { label: string; value: string; help?: string }) {
  return (
    <div className="rounded-lg bg-surface py-2" title={help}>
      <div className="font-semibold tabular-nums">{value}</div>
      <div className="text-[10px] uppercase text-muted">{label}</div>
    </div>
  );
}
