"use client";

import { PageHeader, PageState } from "@/components/page-state";
import { Badge } from "@/components/ui/card";
import { api } from "@/lib/api";
import { useApi } from "@/lib/use-api";
import { useSearchParams } from "next/navigation";
import { Suspense, useState } from "react";

function SignalsInner() {
  const params = useSearchParams();
  const initialQ = params.get("q") ?? "";
  const [q, setQ] = useState(initialQ);
  const [platform, setPlatform] = useState("");

  const query = `?limit=150${q ? `&q=${encodeURIComponent(q)}` : ""}${
    platform ? `&platform=${platform}` : ""
  }`;
  const { data, loading, error } = useApi(() => api.signals(query), [query]);

  const platforms = Array.from(new Set((data ?? []).map((s) => s.platform)));

  return (
    <div>
      <PageHeader title="Signals" subtitle="Every data point — keyword, post, product, search — as a unified fashion signal." />
      <div className="mb-4 flex flex-wrap gap-2">
        <input
          value={q}
          onChange={(e) => setQ(e.target.value)}
          placeholder="Filter signal text…"
          className="rounded-lg border border-line bg-white px-3 py-1.5 text-sm outline-none focus:border-ink/30"
        />
        <select
          value={platform}
          onChange={(e) => setPlatform(e.target.value)}
          className="rounded-lg border border-line bg-white px-3 py-1.5 text-sm capitalize outline-none"
        >
          <option value="">All platforms</option>
          {platforms.map((p) => (
            <option key={p} value={p}>{p}</option>
          ))}
        </select>
      </div>

      {(loading || error) && <PageState loading={loading} error={error} />}
      {!loading && !error && (
        <div className="space-y-2">
          {data!.map((s) => (
            <div key={s.id} className="rounded-xl border border-line bg-white p-4 shadow-card">
              <div className="flex items-start justify-between gap-3">
                <p className="text-sm">{s.text}</p>
                <Badge className="shrink-0 border-line bg-surface capitalize text-muted">{s.platform}</Badge>
              </div>
              <div className="mt-2 flex flex-wrap items-center gap-2 text-xs text-muted">
                <span className="capitalize">{s.category}</span>
                <span>·</span>
                <span>engagement {s.engagement_score.toFixed(1)}</span>
                {s.attributes?.aesthetic && (
                  <>
                    <span>·</span>
                    <span className="capitalize">{String(s.attributes.aesthetic)}</span>
                  </>
                )}
                {s.attributes?.primary_color && (
                  <Badge className="border-line bg-surface capitalize">{String(s.attributes.primary_color)}</Badge>
                )}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

export default function SignalsPage() {
  return (
    <Suspense fallback={<PageState loading error={null} />}>
      <SignalsInner />
    </Suspense>
  );
}
