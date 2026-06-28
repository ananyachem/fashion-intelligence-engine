"use client";

import { PageHeader, PageState } from "@/components/page-state";
import { Badge } from "@/components/ui/card";
import { api } from "@/lib/api";
import { useApi } from "@/lib/use-api";
import { pct, STAGE_STYLES } from "@/lib/utils";
import { useMemo, useState } from "react";

export default function OpportunitiesPage() {
  const { data, loading, error } = useApi(() => api.opportunities("?limit=50"));
  const [stage, setStage] = useState("all");
  const [category, setCategory] = useState("all");

  const categories = useMemo(
    () => Array.from(new Set((data ?? []).map((o) => o.category).filter(Boolean))) as string[],
    [data]
  );

  const rows = (data ?? []).filter(
    (o) =>
      (stage === "all" || o.trend_stage === stage) &&
      (category === "all" || o.category === category)
  );

  return (
    <div>
      <PageHeader
        title="Opportunities"
        subtitle="Top product opportunities ranked by demand × low competition × early stage."
      />
      {(loading || error) && <PageState loading={loading} error={error} />}
      {!loading && !error && (
        <>
          <div className="mb-4 flex flex-wrap gap-2">
            <Select value={stage} onChange={setStage} label="Stage" options={["all", "early", "rising", "peak", "declining"]} />
            <Select value={category} onChange={setCategory} label="Category" options={["all", ...categories]} />
            <span className="ml-auto self-center text-xs text-muted">{rows.length} opportunities</span>
          </div>

          <div className="overflow-hidden rounded-2xl border border-line bg-white shadow-card">
            <table className="w-full text-sm">
              <thead className="border-b border-line bg-surface text-left text-xs text-muted">
                <tr>
                  <th className="px-4 py-3 font-medium">#</th>
                  <th className="px-4 py-3 font-medium">Product idea</th>
                  <th className="px-4 py-3 font-medium">Aesthetic</th>
                  <th className="px-4 py-3 font-medium">Stage</th>
                  <th className="px-4 py-3 font-medium">Demand</th>
                  <th className="px-4 py-3 font-medium">Competition</th>
                  <th className="px-4 py-3 font-medium">Price</th>
                  <th className="px-4 py-3 font-medium">Peak</th>
                  <th className="px-4 py-3 text-right font-medium">Score</th>
                </tr>
              </thead>
              <tbody>
                {rows.map((o, i) => (
                  <tr key={o.id} className="border-b border-line last:border-0 hover:bg-surface">
                    <td className="px-4 py-3 text-muted tabular-nums">{i + 1}</td>
                    <td className="px-4 py-3">
                      <div className="font-medium">{o.title}</div>
                      <div className="text-xs text-muted">{o.rationale}</div>
                    </td>
                    <td className="px-4 py-3 capitalize text-muted">{o.aesthetic ?? "—"}</td>
                    <td className="px-4 py-3"><Badge className={STAGE_STYLES[o.trend_stage] ?? ""}>{o.trend_stage}</Badge></td>
                    <td className="px-4 py-3 tabular-nums">{pct(o.demand_score)}</td>
                    <td className="px-4 py-3 tabular-nums">{pct(o.competition_score)}</td>
                    <td className="px-4 py-3 tabular-nums">${o.price_min.toFixed(0)}–${o.price_max.toFixed(0)}</td>
                    <td className="px-4 py-3 tabular-nums text-muted">~{o.estimated_time_to_peak_weeks}w</td>
                    <td className="px-4 py-3 text-right font-semibold tabular-nums">{o.opportunity_score.toFixed(2)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </>
      )}
    </div>
  );
}

function Select({
  value,
  onChange,
  label,
  options,
}: {
  value: string;
  onChange: (v: string) => void;
  label: string;
  options: string[];
}) {
  return (
    <label className="flex items-center gap-2 rounded-lg border border-line bg-white px-3 py-1.5 text-sm">
      <span className="text-xs text-muted">{label}</span>
      <select value={value} onChange={(e) => onChange(e.target.value)} className="bg-transparent capitalize outline-none">
        {options.map((o) => (
          <option key={o} value={o}>{o}</option>
        ))}
      </select>
    </label>
  );
}
