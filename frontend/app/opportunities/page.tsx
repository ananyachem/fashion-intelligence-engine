"use client";

import { EmptyState, PageHeader, PageState } from "@/components/page-state";
import { Badge, Card, CardContent } from "@/components/ui/card";
import { api } from "@/lib/api";
import type { Opportunity, OpportunityDecisionStatus } from "@/lib/types";
import { useApi } from "@/lib/use-api";
import { pct, STAGE_STYLES, VALIDATION_STYLES } from "@/lib/utils";
import { Check, Eye, FileText, Loader2, Star, X } from "lucide-react";
import { useEffect, useMemo, useState } from "react";

const ACTIONS: { status: OpportunityDecisionStatus; label: string; icon: typeof Eye }[] = [
  { status: "reviewed", label: "Review", icon: Eye },
  { status: "shortlisted", label: "Shortlist", icon: Star },
  { status: "approved", label: "Approve", icon: Check },
  { status: "rejected", label: "Reject", icon: X },
];

export default function OpportunitiesPage() {
  const opportunities = useApi(() => api.opportunities("?limit=50"));
  const [stage, setStage] = useState("all");
  const [category, setCategory] = useState("all");
  const [selectedId, setSelectedId] = useState<string | null>(null);
  const [pending, setPending] = useState<string | null>(null);
  const [actionError, setActionError] = useState<string | null>(null);

  const categories = useMemo(
    () => Array.from(new Set((opportunities.data ?? []).map((o) => o.category).filter(Boolean))) as string[],
    [opportunities.data]
  );

  const rows = (opportunities.data ?? []).filter(
    (o) =>
      (stage === "all" || o.trend_stage === stage) &&
      (category === "all" || o.category === category)
  );

  useEffect(() => {
    if (!selectedId && rows[0]) setSelectedId(rows[0].id);
    if (selectedId && rows.length > 0 && !rows.some((o) => o.id === selectedId)) {
      setSelectedId(rows[0].id);
    }
  }, [rows, selectedId]);

  const selected = rows.find((o) => o.id === selectedId) ?? rows[0] ?? null;
  const evidence = useApi(
    () => selected ? api.opportunityEvidence(selected.id) : Promise.resolve(null),
    [selected?.id]
  );

  async function decide(status: OpportunityDecisionStatus) {
    if (!selected) return;
    setPending(status);
    setActionError(null);
    try {
      await api.decideOpportunity(selected.id, status);
      opportunities.reload();
      evidence.reload();
    } catch (err) {
      setActionError(String(err));
    } finally {
      setPending(null);
    }
  }

  async function convert() {
    if (!selected) return;
    setPending("convert");
    setActionError(null);
    try {
      await api.convertOpportunity(selected.id);
      opportunities.reload();
    } catch (err) {
      setActionError(String(err));
    } finally {
      setPending(null);
    }
  }

  return (
    <div>
      <PageHeader
        title="Opportunity Review"
        subtitle="Ranked apparel opportunities with evidence, limitations, and operator decisions. Convert approved ideas into Printify-ready product briefs."
      />
      {(opportunities.loading || opportunities.error) && (
        <PageState loading={opportunities.loading} error={opportunities.error} onRetry={opportunities.reload} />
      )}
      {!opportunities.loading && !opportunities.error && (
        <>
          <div className="mb-4 flex flex-wrap gap-2">
            <Select value={stage} onChange={setStage} label="Stage" options={["all", "early", "rising", "peak", "declining"]} />
            <Select value={category} onChange={setCategory} label="Category" options={["all", ...categories]} />
            <span className="ml-auto self-center text-xs text-muted">{rows.length} opportunities</span>
          </div>

          {rows.length === 0 ? (
            <EmptyState
              title="No opportunities match these filters"
              detail="Run the pipeline or clear filters to review the current opportunity set."
            />
          ) : (
            <div className="grid grid-cols-1 gap-4 xl:grid-cols-[minmax(0,1.2fr)_minmax(420px,0.8fr)]">
              <OpportunityList rows={rows} selectedId={selected?.id} onSelect={setSelectedId} />
              {selected && (
                <ReviewPanel
                  opportunity={selected}
                  evidence={evidence.data}
                  evidenceLoading={evidence.loading}
                  evidenceError={evidence.error}
                  onRetryEvidence={evidence.reload}
                  onDecide={decide}
                  onConvert={convert}
                  pending={pending}
                  actionError={actionError}
                />
              )}
            </div>
          )}
        </>
      )}
    </div>
  );
}

function OpportunityList({
  rows,
  selectedId,
  onSelect,
}: {
  rows: Opportunity[];
  selectedId?: string;
  onSelect: (id: string) => void;
}) {
  return (
    <div className="overflow-hidden rounded-lg border border-line bg-white shadow-card">
      <table className="w-full text-sm">
        <thead className="border-b border-line bg-surface text-left text-xs text-muted">
          <tr>
            <th className="px-4 py-3 font-medium">Opportunity</th>
            <th className="px-4 py-3 font-medium">Evidence</th>
            <th className="px-4 py-3 font-medium">Stage</th>
            <th className="px-4 py-3 text-right font-medium">Score</th>
          </tr>
        </thead>
        <tbody>
          {rows.map((o) => {
            const validation = o.components?._validation;
            const active = o.id === selectedId;
            return (
              <tr
                key={o.id}
                onClick={() => onSelect(o.id)}
                className={`cursor-pointer border-b border-line last:border-0 hover:bg-surface ${active ? "bg-surface" : ""}`}
              >
                <td className="px-4 py-3">
                  <div className="font-medium">{o.title}</div>
                  <div className="mt-0.5 text-xs capitalize text-muted">
                    {o.aesthetic ?? "unknown aesthetic"} · {o.category ?? "unknown category"}
                  </div>
                  {o.decision && (
                    <Badge className="mt-2 border-line bg-white text-muted">{o.decision.status}</Badge>
                  )}
                </td>
                <td className="px-4 py-3">
                  {validation ? (
                    <>
                      <Badge className={VALIDATION_STYLES[validation.status] ?? ""}>{validation.status}</Badge>
                      <div className="mt-1 text-[10px] text-muted">
                        {validation.corroborating_platforms} platforms · {Math.round(validation.live_ratio * 100)}% live
                      </div>
                    </>
                  ) : (
                    <span className="text-xs text-muted">No verdict</span>
                  )}
                </td>
                <td className="px-4 py-3">
                  <Badge className={STAGE_STYLES[o.trend_stage] ?? ""}>{o.trend_stage}</Badge>
                  <div className="mt-1 text-[10px] text-muted">~{o.estimated_time_to_peak_weeks}w peak</div>
                </td>
                <td className="px-4 py-3 text-right">
                  <div className="font-semibold tabular-nums">{o.opportunity_score.toFixed(2)}</div>
                  <div className="text-[10px] text-muted">{pct(o.demand_score)} demand</div>
                </td>
              </tr>
            );
          })}
        </tbody>
      </table>
    </div>
  );
}

function ReviewPanel({
  opportunity,
  evidence,
  evidenceLoading,
  evidenceError,
  onRetryEvidence,
  onDecide,
  onConvert,
  pending,
  actionError,
}: {
  opportunity: Opportunity;
  evidence: Awaited<ReturnType<typeof api.opportunityEvidence>> | null;
  evidenceLoading: boolean;
  evidenceError: string | null;
  onRetryEvidence: () => void;
  onDecide: (status: OpportunityDecisionStatus) => void;
  onConvert: () => void;
  pending: string | null;
  actionError: string | null;
}) {
  const validation = opportunity.components?._validation;
  return (
    <Card className="rounded-lg">
      <CardContent className="space-y-5 pt-5">
        <div>
          <div className="flex items-start justify-between gap-3">
            <div>
              <h2 className="text-lg font-semibold">{opportunity.title}</h2>
              <p className="mt-1 text-sm text-muted">{opportunity.target_audience}</p>
            </div>
            <div className="text-right">
              <div className="text-2xl font-semibold tabular-nums">{opportunity.opportunity_score.toFixed(2)}</div>
              <div className="text-[10px] uppercase text-muted">Opportunity score</div>
            </div>
          </div>
        </div>

        <div className="grid grid-cols-3 gap-2">
          <Metric label="Demand" value={pct(opportunity.demand_score)} />
          <Metric label="Competition" value={pct(opportunity.competition_score)} />
          <Metric label="Confidence" value={pct(opportunity.confidence_score)} />
        </div>

        <section>
          <h3 className="text-xs font-semibold uppercase text-muted">Why recommended</h3>
          <p className="mt-2 text-sm">{opportunity.rationale}</p>
          <p className="mt-2 text-sm">
            Direction: create a {opportunity.aesthetic ?? "trend-led"} print for a {opportunity.product_type ?? "POD blank"} in {opportunity.primary_color ?? "a trend-relevant palette"}.
          </p>
        </section>

        <section>
          <h3 className="text-xs font-semibold uppercase text-muted">Evidence quality</h3>
          {validation ? (
            <div className="mt-2 rounded-lg border border-line p-3">
              <Badge className={VALIDATION_STYLES[validation.status] ?? ""}>{validation.status}</Badge>
              <div className="mt-2 grid grid-cols-3 gap-2 text-xs">
                <Metric label="Signals" value={String(validation.supporting_signals)} compact />
                <Metric label="Platforms" value={String(validation.corroborating_platforms)} compact />
                <Metric label="Live data" value={`${Math.round(validation.live_ratio * 100)}%`} compact />
              </div>
              <ul className="mt-3 space-y-1 text-xs text-muted">
                {validation.reasons.map((reason) => <li key={reason}>{reason}</li>)}
              </ul>
            </div>
          ) : (
            <p className="mt-2 text-sm text-muted">No validation verdict attached. Rerun the full pipeline before approval.</p>
          )}
        </section>

        <section>
          <h3 className="text-xs font-semibold uppercase text-muted">Limitations</h3>
          {(evidenceLoading || evidenceError) && (
            <PageState loading={evidenceLoading} error={evidenceError} onRetry={onRetryEvidence} />
          )}
          {!evidenceLoading && !evidenceError && evidence && (
            <ul className="mt-2 space-y-1 text-sm text-muted">
              {evidence.limitations.map((item) => <li key={item}>{item}</li>)}
            </ul>
          )}
        </section>

        <section>
          <h3 className="text-xs font-semibold uppercase text-muted">Supporting signals</h3>
          {!evidenceLoading && !evidenceError && evidence && (
            evidence.signals.length ? (
              <div className="mt-2 max-h-64 space-y-2 overflow-auto pr-1">
                {evidence.signals.map((signal) => (
                  <div key={signal.id} className="rounded-lg border border-line p-3 text-sm">
                    <div className="mb-1 flex items-center justify-between gap-2 text-xs text-muted">
                      <span className="capitalize">{signal.platform} · {signal.provenance}</span>
                      <span>{signal.engagement_score.toFixed(2)}</span>
                    </div>
                    <p>{signal.text}</p>
                  </div>
                ))}
              </div>
            ) : (
              <p className="mt-2 text-sm text-muted">No source signals matched the current opportunity attributes.</p>
            )
          )}
        </section>

        <section>
          <h3 className="text-xs font-semibold uppercase text-muted">Operator action</h3>
          <div className="mt-2 flex flex-wrap gap-2">
            {ACTIONS.map(({ status, label, icon: Icon }) => (
              <button
                key={status}
                onClick={() => onDecide(status)}
                disabled={pending !== null}
                className="inline-flex items-center gap-2 rounded-md border border-line px-3 py-2 text-sm font-medium hover:bg-surface disabled:opacity-50"
              >
                {pending === status ? <Loader2 className="h-4 w-4 animate-spin" /> : <Icon className="h-4 w-4" />}
                {label}
              </button>
            ))}
            <button
              onClick={onConvert}
              disabled={pending !== null}
              className="inline-flex items-center gap-2 rounded-md bg-ink px-3 py-2 text-sm font-medium text-white hover:bg-ink-soft disabled:opacity-50"
            >
              {pending === "convert" ? <Loader2 className="h-4 w-4 animate-spin" /> : <FileText className="h-4 w-4" />}
              Convert to brief
            </button>
          </div>
          {opportunity.decision && (
            <p className="mt-2 text-xs text-muted">Current decision: {opportunity.decision.status}</p>
          )}
          {actionError && <p className="mt-2 text-xs text-rose-600">{actionError}</p>}
        </section>
      </CardContent>
    </Card>
  );
}

function Metric({ label, value, compact = false }: { label: string; value: string; compact?: boolean }) {
  return (
    <div className="rounded-lg bg-surface py-2 text-center">
      <div className={`${compact ? "text-sm" : "text-base"} font-semibold tabular-nums`}>{value}</div>
      <div className="text-[10px] uppercase text-muted">{label}</div>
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
