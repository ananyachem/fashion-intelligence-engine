"use client";

import { PageHeader, PageState } from "@/components/page-state";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { api } from "@/lib/api";
import { useApi } from "@/lib/use-api";

export default function SettingsPage() {
  const { data, loading, error } = useApi(api.overview);

  return (
    <div>
      <PageHeader title="Settings" subtitle="Engine configuration and data sources." />
      {(loading || error) && <PageState loading={loading} error={error} />}
      {!loading && !error && data && (
        <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
          <Card>
            <CardHeader><CardTitle>Engine status</CardTitle></CardHeader>
            <CardContent className="space-y-3 text-sm">
              <Row label="AI extraction" value={data.ai_enabled ? "OpenAI enabled" : "Heuristic fallback"} ok={data.ai_enabled} />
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
              <p className="mt-4 text-xs text-muted">
                Configure API keys and set <code className="rounded bg-surface px-1">ENABLE_LIVE_COLLECTORS=true</code> in
                the backend <code className="rounded bg-surface px-1">.env</code> to switch from sample data to live
                collection.
              </p>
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
