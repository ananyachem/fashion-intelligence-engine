"use client";

import { ShareBarChart, TimeSeriesChart } from "@/components/charts";
import { PageHeader, PageState } from "@/components/page-state";
import { Badge, Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { api } from "@/lib/api";
import { useApi } from "@/lib/use-api";
import { STAGE_STYLES } from "@/lib/utils";
import { useState } from "react";

const GROUPS = ["day", "week", "month", "year"];
const GROUP_LABEL: Record<string, string> = {
  day: "Daily",
  week: "Weekly",
  month: "Monthly",
  year: "Yearly",
};

export default function InsightsPage() {
  const demo = useApi(api.insights.demographics);
  const regions = useApi(api.insights.regions);

  // Selected style: "all" = aggregate across every trending aesthetic.
  const [selected, setSelected] = useState<string>("all");
  const [group, setGroup] = useState("week");

  const segments = demo.data?.segments ?? [];
  const current = segments.find((s) => s.aesthetic === selected);

  // The momentum timeline tracks whichever style is selected (top one for "all").
  const concept = selected === "all" ? segments[0]?.aesthetic ?? "coquette" : selected;
  const timeline = useApi(
    () => api.insights.trendTimeline(concept, group, group === "year" ? 730 : 365),
    [concept, group]
  );

  // Which distributions feed the three charts.
  const byAge = current ? current.by_age : demo.data?.by_age ?? [];
  const byGender = current ? current.by_gender : demo.data?.by_gender ?? [];
  const byPlatform = current ? current.by_platform : demo.data?.by_platform ?? [];

  return (
    <div className="space-y-8">
      <PageHeader
        title="Insights"
        subtitle="Pick a style to see exactly who to target — the charts and momentum shift to that aesthetic."
      />

      {(demo.loading || demo.error) && <PageState loading={demo.loading} error={demo.error} />}
      {demo.data && (
        <>
          {/* ---- Style selector ---- */}
          <div className="flex flex-wrap gap-1.5">
            <StylePill active={selected === "all"} onClick={() => setSelected("all")}>
              All styles
            </StylePill>
            {segments.map((s) => (
              <StylePill
                key={s.aesthetic}
                active={selected === s.aesthetic}
                onClick={() => setSelected(s.aesthetic)}
              >
                {s.aesthetic}
              </StylePill>
            ))}
          </div>

          {/* ---- Who to target (selected style) ---- */}
          <Card>
            <CardContent className="pt-5">
              {current ? (
                <div className="flex flex-wrap items-start justify-between gap-3">
                  <div className="max-w-xl">
                    <div className="flex items-center gap-2">
                      <h2 className="text-lg font-semibold capitalize">{current.aesthetic}</h2>
                      <Badge className={STAGE_STYLES[current.trend_stage] ?? ""}>
                        {current.trend_stage}
                      </Badge>
                    </div>
                    <p className="mt-1 text-sm text-muted">{current.summary}</p>
                  </div>
                  <div className="flex flex-wrap gap-1.5 text-xs">
                    <Chip>{current.age_range} yrs</Chip>
                    <Chip className="capitalize">{current.gender}</Chip>
                    <Chip className="capitalize">{current.spend} spend</Chip>
                    <Chip>skews {current.region_skew.slice(0, 3).join(", ")}</Chip>
                  </div>
                </div>
              ) : (
                <p className="text-sm text-muted">
                  Aggregate audience across every trending aesthetic, weighted by trend strength.
                  Pick a style above to drill into a single aesthetic.
                </p>
              )}
            </CardContent>
          </Card>

          {/* ---- Shifting charts ---- */}
          <div className="grid grid-cols-1 gap-4 lg:grid-cols-3">
            <Card>
              <CardHeader><CardTitle>Age bracket</CardTitle></CardHeader>
              <CardContent>
                <ShareBarChart data={byAge.map((d) => ({ label: d.bracket, value: d.weight_pct }))} />
              </CardContent>
            </Card>
            <Card>
              <CardHeader><CardTitle>Gender skew</CardTitle></CardHeader>
              <CardContent>
                <ShareBarChart data={byGender.map((d) => ({ label: d.gender, value: d.weight_pct }))} />
              </CardContent>
            </Card>
            <Card>
              <CardHeader><CardTitle>Where they are</CardTitle></CardHeader>
              <CardContent>
                <ShareBarChart data={byPlatform.map((d) => ({ label: d.platform, value: d.weight_pct }))} />
              </CardContent>
            </Card>
          </div>

          {/* ---- Momentum over time for the selected style ---- */}
          <section className="space-y-4">
            <div className="flex flex-wrap items-end justify-between gap-3">
              <div>
                <h2 className="text-sm font-semibold uppercase tracking-wide text-muted">
                  Momentum over time
                </h2>
                <p className="mt-0.5 text-sm text-muted">
                  Signal volume for{" "}
                  <span className="font-medium capitalize text-ink">{concept}</span>.
                </p>
              </div>
              <div className="flex gap-1.5">
                {GROUPS.map((g) => (
                  <button
                    key={g}
                    onClick={() => setGroup(g)}
                    className={`rounded-full border px-3 py-1 text-xs ${
                      group === g
                        ? "border-ink bg-ink text-white"
                        : "border-line bg-white text-muted hover:text-ink"
                    }`}
                  >
                    {GROUP_LABEL[g]}
                  </button>
                ))}
              </div>
            </div>

            <Card>
              <CardContent className="pt-5">
                {(timeline.loading || timeline.error) && (
                  <PageState loading={timeline.loading} error={timeline.error} />
                )}
                {timeline.data && timeline.data.length > 0 && (
                  <TimeSeriesChart data={timeline.data} />
                )}
                {timeline.data && timeline.data.length === 0 && (
                  <div className="py-16 text-center text-sm text-muted">
                    No signals for “{concept}” in this window yet — collect more data or try another style.
                  </div>
                )}
              </CardContent>
            </Card>
          </section>
        </>
      )}

      {/* ---- Regional demand ---- */}
      <section className="space-y-4">
        <h2 className="text-sm font-semibold uppercase tracking-wide text-muted">Regional demand</h2>
        {(regions.loading || regions.error) && (
          <PageState loading={regions.loading} error={regions.error} />
        )}
        {regions.data && (
          <div className="grid grid-cols-2 gap-3 md:grid-cols-3 lg:grid-cols-5">
            {regions.data.map((r) => (
              <Card key={r.region}>
                <CardContent className="pt-4">
                  <div className="text-xs uppercase tracking-wide text-muted">{r.region}</div>
                  <div className="mt-1 text-2xl font-semibold tabular-nums">{r.signals}</div>
                  <div className="text-xs text-muted">avg engagement {r.avg_engagement.toFixed(2)}</div>
                </CardContent>
              </Card>
            ))}
          </div>
        )}
      </section>
    </div>
  );
}

function StylePill({
  active,
  onClick,
  children,
}: {
  active: boolean;
  onClick: () => void;
  children: React.ReactNode;
}) {
  return (
    <button
      onClick={onClick}
      className={`rounded-full border px-3 py-1 text-xs capitalize transition-colors ${
        active
          ? "border-ink bg-ink text-white"
          : "border-line bg-white text-muted hover:text-ink"
      }`}
    >
      {children}
    </button>
  );
}

function Chip({ children, className = "" }: { children: React.ReactNode; className?: string }) {
  return (
    <span className={`rounded-full border border-line bg-surface px-2 py-0.5 ${className}`}>
      {children}
    </span>
  );
}
