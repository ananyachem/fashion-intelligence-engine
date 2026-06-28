"use client";

import { ColorChart, PlatformChart, VelocityChart } from "@/components/charts";
import { PageState } from "@/components/page-state";
import { Badge, Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { api } from "@/lib/api";
import { useApi } from "@/lib/use-api";
import { STAGE_STYLES } from "@/lib/utils";
import Link from "next/link";

function Stat({ label, value, sub }: { label: string; value: React.ReactNode; sub?: string }) {
  return (
    <Card>
      <CardHeader>
        <CardTitle>{label}</CardTitle>
      </CardHeader>
      <CardContent>
        <div className="text-2xl font-semibold tracking-tight">{value}</div>
        {sub && <div className="mt-1 text-xs text-muted">{sub}</div>}
      </CardContent>
    </Card>
  );
}

export default function OverviewPage() {
  const ov = useApi(api.overview);
  const velocity = useApi(() => api.velocity(14));
  const platforms = useApi(api.platformComparison);
  const colors = useApi(() => api.trends("?level=color&limit=6"));
  const opps = useApi(() => api.opportunities("?limit=6"));

  if (ov.loading || ov.error)
    return <PageState loading={ov.loading} error={ov.error} />;
  const o = ov.data!;

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-xl font-semibold tracking-tight">Overview</h1>
        <p className="mt-0.5 text-sm text-muted">
          What is about to become popular — and what to design now.
          {!o.ai_enabled && (
            <span className="ml-2 text-amber-600">
              (running in heuristic mode — set OPENAI_API_KEY for richer AI output)
            </span>
          )}
        </p>
      </div>

      <div className="grid grid-cols-2 gap-4 lg:grid-cols-5">
        <Stat label="Total signals" value={o.total_signals.toLocaleString()} sub={`${o.normalized_signals} normalized`} />
        <Stat label="Emerging trends" value={o.emerging_trends} sub="early + rising stage" />
        <Stat label="Fastest category" value={o.top_categories[0]?.category ?? "—"} sub={`${o.top_categories[0]?.count ?? 0} signals`} />
        <Stat label="Top aesthetic" value={<span className="capitalize">{o.top_aesthetic ?? "—"}</span>} />
        <Stat label="Top color" value={<span className="capitalize">{o.top_color ?? "—"}</span>} />
      </div>

      <div className="grid grid-cols-1 gap-4 lg:grid-cols-3">
        <Card className="lg:col-span-2">
          <CardHeader><CardTitle>Trend velocity (signals / day)</CardTitle></CardHeader>
          <CardContent>
            {!velocity.loading && velocity.data && <VelocityChart data={velocity.data} />}
          </CardContent>
        </Card>
        <Card>
          <CardHeader><CardTitle>Platform comparison</CardTitle></CardHeader>
          <CardContent>
            {!platforms.loading && platforms.data && <PlatformChart data={platforms.data} />}
          </CardContent>
        </Card>
      </div>

      <div className="grid grid-cols-1 gap-4 lg:grid-cols-3">
        <Card>
          <CardHeader><CardTitle>Top colors by trend score</CardTitle></CardHeader>
          <CardContent>
            {!colors.loading && colors.data && (
              <ColorChart data={colors.data.map((c) => ({ label: c.label, trend_score: c.trend_score }))} />
            )}
          </CardContent>
        </Card>

        <Card className="lg:col-span-2">
          <CardHeader className="flex flex-row items-center justify-between">
            <CardTitle>Top opportunities</CardTitle>
            <Link href="/opportunities" className="text-xs text-muted hover:text-ink">View all →</Link>
          </CardHeader>
          <CardContent className="space-y-2">
            {opps.data?.map((op) => (
              <Link
                key={op.id}
                href="/opportunities"
                className="flex items-center justify-between rounded-lg border border-line px-3 py-2.5 hover:bg-surface"
              >
                <div className="min-w-0">
                  <div className="truncate text-sm font-medium">{op.title}</div>
                  <div className="text-xs text-muted">
                    ${op.price_min.toFixed(0)}–${op.price_max.toFixed(0)} · ~{op.estimated_time_to_peak_weeks}w to peak
                  </div>
                </div>
                <div className="flex items-center gap-2">
                  <Badge className={STAGE_STYLES[op.trend_stage] ?? ""}>{op.trend_stage}</Badge>
                  <span className="w-10 text-right text-sm font-semibold tabular-nums">
                    {op.opportunity_score.toFixed(2)}
                  </span>
                </div>
              </Link>
            ))}
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
