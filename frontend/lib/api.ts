import type {
  CollectorHealth,
  CollectorSummary,
  Competitor,
  DailyDrop,
  DemographicBreakdown,
  GenderInsight,
  Graph,
  Opportunity,
  OpportunityDecisionStatus,
  OpportunityEvidence,
  Overview,
  Product,
  RegionInsight,
  Signal,
  TimeSeriesPoint,
  Trend,
  TrendValidation,
  ValidationSummary,
} from "./types";

// In the browser we hit the Next.js rewrite proxy (/api -> backend).
const BASE = "";

async function get<T>(path: string): Promise<T> {
  const res = await fetch(`${BASE}${path}`, { cache: "no-store" });
  if (!res.ok) throw new Error(await errorMessage(res, path));
  return res.json();
}

async function post<T>(path: string, body?: unknown): Promise<T> {
  const res = await fetch(`${BASE}${path}`, {
    method: "POST",
    headers: body == null ? undefined : { "Content-Type": "application/json" },
    body: body == null ? undefined : JSON.stringify(body),
  });
  if (!res.ok) throw new Error(await errorMessage(res, path));
  return res.json();
}

async function errorMessage(res: Response, path: string) {
  try {
    const data = await res.json();
    const detail = typeof data.detail === "string" ? data.detail : JSON.stringify(data.detail);
    return `${path} -> ${res.status}${detail ? ` (${detail})` : ""}`;
  } catch {
    return `${path} -> ${res.status}`;
  }
}

export const api = {
  overview: () => get<Overview>("/api/overview"),
  platformComparison: () =>
    get<{ platform: string; signals: number; avg_engagement: number }[]>(
      "/api/platform-comparison"
    ),
  velocity: (days = 14) =>
    get<{ date: string; signals: number; engagement: number }[]>(
      `/api/velocity?days=${days}`
    ),
  trends: (params = "") => get<Trend[]>(`/api/trends${params}`),
  opportunities: (params = "") => get<Opportunity[]>(`/api/opportunities${params}`),
  opportunityEvidence: (id: string) => get<OpportunityEvidence>(`/api/opportunities/${id}/evidence`),
  decideOpportunity: (id: string, status: OpportunityDecisionStatus, notes?: string) =>
    post<Opportunity>(`/api/opportunities/${id}/decision`, { status, notes }),
  convertOpportunity: (id: string) => post<Product>(`/api/opportunities/${id}/convert`),
  products: () => get<Product[]>("/api/products?limit=50"),
  signals: (params = "?limit=100") => get<Signal[]>(`/api/signals${params}`),
  competitors: () => get<Competitor[]>("/api/competitors"),
  graph: () => get<Graph>("/api/graph?max_nodes=50&min_weight=0.05"),
  insights: {
    regions: () => get<RegionInsight[]>("/api/insights/regions"),
    genders: () => get<GenderInsight[]>("/api/insights/genders"),
    demographics: () => get<DemographicBreakdown>("/api/insights/demographics"),
    dailyDrop: (limit = 5) => get<DailyDrop[]>(`/api/insights/daily-drop?limit=${limit}`),
    timeSeries: (days = 90, groupBy = "week") =>
      get<TimeSeriesPoint[]>(`/api/insights/time-series?days=${days}&group_by=${groupBy}`),
    trendTimeline: (label: string, groupBy = "week", days = 365) =>
      get<TimeSeriesPoint[]>(
        `/api/insights/trend-timeline?label=${encodeURIComponent(label)}&group_by=${groupBy}&days=${days}`
      ),
  },

  system: {
    collectorHealth: () => get<CollectorHealth[]>("/api/collectors/health"),
    collectorSummary: () => get<CollectorSummary>("/api/collectors/summary"),
    validation: (status = "") =>
      get<TrendValidation[]>(`/api/validation${status ? `?status=${status}` : ""}`),
    validationSummary: () => get<ValidationSummary>("/api/validation/summary"),
  },

  runPipeline: () => post<Record<string, unknown>>("/api/run?collect=true"),
  collect: () => post<Record<string, unknown>>("/api/collect"),
};
