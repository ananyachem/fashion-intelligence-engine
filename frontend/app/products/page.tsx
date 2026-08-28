"use client";

import { EmptyState, PageHeader, PageState } from "@/components/page-state";
import { Badge, Card, CardContent } from "@/components/ui/card";
import { api } from "@/lib/api";
import { useApi } from "@/lib/use-api";

type Demographic = {
  age?: string;
  age_range?: string;
  gender?: string;
  platforms?: string[];
  region_skew?: string[];
  summary?: string;
};
type Economics = {
  base_cost?: number;
  suggested_retail?: number;
  profit_per_unit?: number;
  margin?: number;
};

export default function ProductsPage() {
  const { data, loading, error, reload } = useApi(api.products);

  return (
    <div>
      <PageHeader
        title="Designs"
        subtitle="Print-on-demand designs to generate and drop on Shopify — each with artwork prompt, the Printify blank, unit economics, and who to target. No inventory, no MOQ."
      />
      {(loading || error) && <PageState loading={loading} error={error} onRetry={reload} />}
      {!loading && !error && data && data.length === 0 && (
        <EmptyState
          title="No product briefs yet"
          detail="Approve or convert an opportunity from the Opportunity Review page, or run the full pipeline to generate briefs."
        />
      )}
      {!loading && !error && data && data.length > 0 && (
        <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">
          {data.map((p) => {
            const spec = p.design_spec as Record<string, unknown>;
            const demo = (spec.demographic ?? {}) as Demographic;
            const econ = (spec.pod_economics ?? {}) as Economics;
            const artPrompt = spec.art_prompt as string | undefined;
            return (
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

                  {artPrompt && (
                    <div className="mt-4 rounded-lg bg-surface p-3 text-sm">
                      <div className="mb-1 text-[11px] font-medium uppercase tracking-wide text-muted">
                        🎨 Artwork prompt (Midjourney / DALL·E)
                      </div>
                      <p className="text-ink/80">{artPrompt}</p>
                    </div>
                  )}

                  <div className="mt-4 grid grid-cols-1 gap-3 text-sm sm:grid-cols-2">
                    <Field label="Blank" value={spec.blank_product as string} />
                    <Field label="Print method" value={spec.print_method as string} />
                    <Field label="Placement" value={spec.print_placement as string} />
                    <Field label="Fit" value={p.fit_recommendations} />
                  </div>

                  {(econ.suggested_retail != null || demo.age || demo.age_range) && (
                    <div className="mt-4 grid grid-cols-2 gap-2 sm:grid-cols-4">
                      <Econ label="Base" value={econ.base_cost != null ? `$${econ.base_cost.toFixed(2)}` : "—"} />
                      <Econ label="Retail" value={econ.suggested_retail != null ? `$${econ.suggested_retail.toFixed(2)}` : "—"} />
                      <Econ label="Profit/unit" value={econ.profit_per_unit != null ? `$${econ.profit_per_unit.toFixed(2)}` : "—"} />
                      <Econ label="Margin" value={econ.margin != null ? `${Math.round(econ.margin * 100)}%` : "—"} />
                    </div>
                  )}

                  <div className="mt-4 rounded-lg border border-line p-3 text-sm">
                    <div className="text-[11px] font-medium uppercase tracking-wide text-muted">Target customer</div>
                    <div className="mt-1">{p.target_audience}</div>
                    <div className="mt-2 flex flex-wrap items-center gap-1.5 text-xs text-muted">
                      {(demo.age || demo.age_range) && <Tag>{demo.age ?? demo.age_range} yrs</Tag>}
                      {demo.gender && <Tag className="capitalize">{demo.gender}</Tag>}
                      {(demo.platforms ?? []).map((pl) => (
                        <Tag key={pl} className="capitalize">{pl}</Tag>
                      ))}
                      {demo.region_skew && demo.region_skew.length > 0 && (
                        <span>· skews {demo.region_skew.slice(0, 3).join(", ")}</span>
                      )}
                    </div>
                  </div>

                  <div className="mt-4 space-y-2 rounded-lg bg-surface p-3 text-sm">
                    <Copy label="TikTok hook" value={p.tiktok_hook} />
                    <Copy label="Instagram" value={p.instagram_caption} />
                    <Copy label="Shopify" value={p.shopify_description} />
                    <Copy label="Fulfillment" value={p.manufacturing_notes} />
                  </div>

                  <div className="mt-3 flex flex-wrap gap-1.5">
                    {p.seo_keywords.slice(0, 6).map((k, idx) => (
                      <span key={`${k}-${idx}`} className="rounded-md bg-surface px-2 py-0.5 text-xs text-muted">#{k}</span>
                    ))}
                  </div>
                </CardContent>
              </Card>
            );
          })}
        </div>
      )}
    </div>
  );
}

function Field({ label, value }: { label: string; value: string | null | undefined }) {
  if (!value) return null;
  return (
    <div>
      <div className="text-[11px] uppercase tracking-wide text-muted">{label}</div>
      <div className="mt-0.5 capitalize">{value}</div>
    </div>
  );
}

function Econ({ label, value }: { label: string; value: string }) {
  return (
    <div className="rounded-lg bg-surface py-2 text-center">
      <div className="text-[10px] uppercase text-muted">{label}</div>
      <div className="font-semibold tabular-nums">{value}</div>
    </div>
  );
}

function Tag({ children, className = "" }: { children: React.ReactNode; className?: string }) {
  return (
    <span className={`rounded-full border border-line bg-white px-2 py-0.5 ${className}`}>
      {children}
    </span>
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
