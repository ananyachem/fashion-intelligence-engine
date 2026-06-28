"use client";

import { PageHeader, PageState } from "@/components/page-state";
import { Badge, Card, CardContent } from "@/components/ui/card";
import { api } from "@/lib/api";
import { useApi } from "@/lib/use-api";

export default function ProductsPage() {
  const { data, loading, error } = useApi(api.products);

  return (
    <div>
      <PageHeader title="Products" subtitle="AI-generated, launch-ready product designs for the top opportunities." />
      {(loading || error) && <PageState loading={loading} error={error} />}
      {!loading && !error && (
        <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">
          {data!.map((p) => (
            <Card key={p.id}>
              <CardContent className="pt-5">
                <div className="flex items-start justify-between gap-2">
                  <h3 className="font-semibold">{p.name}</h3>
                  <Badge className="border-line bg-surface text-muted">{p.source}</Badge>
                </div>
                <p className="mt-2 text-sm text-muted">{p.description}</p>

                <div className="mt-3 flex flex-wrap gap-1.5">
                  {p.color_palette.map((c) => (
                    <Badge key={c} className="border-line bg-surface capitalize">{c}</Badge>
                  ))}
                </div>

                <div className="mt-4 grid grid-cols-1 gap-3 text-sm sm:grid-cols-2">
                  <Field label="Fabric" value={p.fabric_recommendations.join(", ")} />
                  <Field label="Fit" value={p.fit_recommendations} />
                  <Field label="Manufacturing" value={p.manufacturing_notes} />
                  <Field label="Audience" value={p.target_audience} />
                </div>

                <div className="mt-4 space-y-2 rounded-lg bg-surface p-3 text-sm">
                  <Copy label="TikTok hook" value={p.tiktok_hook} />
                  <Copy label="Instagram" value={p.instagram_caption} />
                  <Copy label="Shopify" value={p.shopify_description} />
                </div>

                <div className="mt-3 flex flex-wrap gap-1.5">
                  {p.seo_keywords.slice(0, 6).map((k) => (
                    <span key={k} className="rounded-md bg-surface px-2 py-0.5 text-xs text-muted">#{k}</span>
                  ))}
                </div>
              </CardContent>
            </Card>
          ))}
        </div>
      )}
    </div>
  );
}

function Field({ label, value }: { label: string; value: string | null }) {
  if (!value) return null;
  return (
    <div>
      <div className="text-[11px] uppercase tracking-wide text-muted">{label}</div>
      <div className="mt-0.5">{value}</div>
    </div>
  );
}

function Copy({ label, value }: { label: string; value: string | null }) {
  if (!value) return null;
  return (
    <div className="text-xs">
      <span className="font-medium text-muted">{label}: </span>
      <span>{value}</span>
    </div>
  );
}
