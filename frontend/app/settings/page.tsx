"use client";

import { PageHeader, PageState } from "@/components/page-state";
import { Badge, Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { api } from "@/lib/api";
import { useApi } from "@/lib/use-api";
import { VALIDATION_STYLES } from "@/lib/utils";

export default function SettingsPage() {
  const { data, loading, error } = useApi(api.overview);
  const colSummary = useApi(api.system.collectorSummary);
  const health = useApi(api.system.collectorHealth);
  const valSummary = useApi(api.system.validationSummary);

  return (
    <div className="space-y-6">
      <PageHeader title="Settings" subtitle="dangocloset trend engine — reliability, validation, and data sources." />
      {(loading || error) && <PageState loading={loading} error={error} />}

      {/* ---- Data reliability ---- */}
      <Card>
        <CardHeader className="flex flex-row items-center justify-between">
          <CardTitle>Data reliability</CardTitle>
          {colSummary.data && (
            <span className="text-xs text-muted">
              {colSummary.data.live}/{colSummary.data.collectors} sources live ({colSummary.data.live_pct}%)
              {colSummary.data.strict_live && " · STRICT"}
            </span>
          )}
        </CardHeader>
        <CardContent>
          {health.loading && <div className="text-sm text-muted">Loading…</div>}
          <div className="grid grid-cols-1 gap-2 sm:grid-cols-2 lg:grid-cols-3">
            {health.data?.map((h) => (
              <div key={h.platform} className="flex items-center justify-between rounded-lg border border-line px-3 py-2">
                <div className="min-w-0">
                  <div className="text-sm font-medium capitalize">{h.platform.replace("_", " ")}</div>
                  <div className="truncate text-[11px] text-muted" title={h.error ?? ""}>
                    {h.count} signals · {Math.round(h.duration_ms)}ms{h.error ? ` · ${h.error.slice(0, 24)}` : ""}
                  </div>
                </div>
                <span
                  className={`shrink-0 rounded-full border px-2 py-0.5 text-[11px] ${
                    h.live
                      ? "border-emerald-200 bg-emerald-50 text-emerald-700"
                      : "border-amber-200 bg-amber-50 text-amber-700"
                  }`}
                >
                  {h.live ? "live" : "fallback"}
                </span>
              </div>
            ))}
          </div>
          <p className="mt-3 text-xs text-muted">
            “Fallback” means the live source failed and bundled sample data was substituted. Set{" "}
            <code className="rounded bg-surface px-1">STRICT_LIVE=true</code> in production so failed sources return nothing instead.
          </p>
        </CardContent>
      </Card>

      {/* ---- Trend validation ---- */}
      <Card>
        <CardHeader><CardTitle>Trend validation</CardTitle></CardHeader>
        <CardContent>
          {valSummary.data ? (
            <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">
              {(["validated", "emerging", "unconfirmed", "noise"] as const).map((k) => (
                <div key={k} className="rounded-lg border border-line p-3 text-center">
                  <div className="text-2xl font-semibold tabular-nums">{valSummary.data![k]}</div>
                  <Badge className={`mt-1 ${VALIDATION_STYLES[k]}`}>{k}</Badge>
                </div>
              ))}
            </div>
          ) : (
            <div className="text-sm text-muted">Loading…</div>
          )}
          <p className="mt-3 text-xs text-muted">
            Trends are corroborated across platforms and weighted by how much of their support is live data. Only
            non-noise trends become opportunities.
          </p>
        </CardContent>
      </Card>

      {!loading && !error && data && (
        <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
          <Card>
            <CardHeader><CardTitle>Engine status</CardTitle></CardHeader>
            <CardContent className="space-y-3 text-sm">
              <Row label="AI extraction" value={data.ai_enabled ? "OpenAI enabled" : "Heuristic"} ok={data.ai_enabled} />
              <Row label="Live collectors" value={data.live_collectors ? "Live network" : "Sample data"} ok={data.live_collectors} />
              <Row label="Signals collected" value={data.total_signals.toLocaleString()} />
              <Row label="Opportunities" value={String(data.opportunities)} />
            </CardContent>
          </Card>

          <Card>
            <CardHeader><CardTitle>Data sources ({data.platforms.length})</CardTitle></CardHeader>
            <CardContent>
              <div className="flex flex-wrap gap-2">
                {data.platforms.map((p) => (
                  <span key={p} className="rounded-lg border border-line bg-surface px-3 py-1.5 text-sm capitalize">
                    {p.replace("_", " ")}
                  </span>
                ))}
              </div>
            </CardContent>
          </Card>
        </div>
      )}
    </div>
  );
}

function Row({ label, value, ok }: { label: string; value: string; ok?: boolean }) {
  return (
    <div className="flex items-center justify-between">
      <span className="text-muted">{label}</span>
      <span className={`font-medium ${ok === true ? "text-emerald-600" : ok === false ? "text-amber-600" : ""}`}>
        {value}
      </span>
    </div>
  );
}
