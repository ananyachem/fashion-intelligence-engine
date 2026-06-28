"use client";

import { PageHeader, PageState } from "@/components/page-state";
import { Card, CardContent } from "@/components/ui/card";
import { api } from "@/lib/api";
import { useApi } from "@/lib/use-api";
import { pct } from "@/lib/utils";

export default function CompetitorsPage() {
  const { data, loading, error } = useApi(api.competitors);

  return (
    <div>
      <PageHeader title="Competitors" subtitle="New-product cadence, aesthetic focus, pricing and saturation vs emerging trends." />
      {(loading || error) && <PageState loading={loading} error={error} />}
      {!loading && !error && (
        <div className="grid grid-cols-1 gap-4 md:grid-cols-2 xl:grid-cols-3">
          {data!.map((c) => (
            <Card key={c.id}>
              <CardContent className="pt-5">
                <div className="flex items-center justify-between">
                  <h3 className="font-semibold">{c.name}</h3>
                  <span className="text-xs text-muted">{c.new_product_frequency.toFixed(0)} new/wk</span>
                </div>

                <div className="mt-3">
                  <div className="mb-1 flex justify-between text-xs text-muted">
                    <span>Saturation</span><span>{pct(c.saturation_score)}</span>
                  </div>
                  <div className="h-1.5 overflow-hidden rounded-full bg-line">
                    <div className="h-full rounded-full bg-rose-500" style={{ width: pct(c.saturation_score) }} />
                  </div>
                </div>

                <div className="mt-4 text-xs">
                  <div className="text-[11px] uppercase tracking-wide text-muted">Aesthetic focus</div>
                  <div className="mt-1 flex flex-wrap gap-1.5">
                    {Object.entries(c.aesthetic_focus).map(([k, v]) => (
                      <span key={k} className="rounded-md bg-surface px-2 py-0.5 capitalize">
                        {k} {pct(v)}
                      </span>
                    ))}
                  </div>
                </div>

                <div className="mt-3 flex justify-between text-sm">
                  <span className="text-muted">Pricing</span>
                  <span className="tabular-nums">
                    ${c.pricing_bands.low}–${c.pricing_bands.high}
                  </span>
                </div>
              </CardContent>
            </Card>
          ))}
        </div>
      )}
    </div>
  );
}
