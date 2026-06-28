import type {
  Competitor,
  Graph,
  Opportunity,
  Overview,
  Product,
  Signal,
  Trend,
} from "./types";

// In the browser we hit the Next.js rewrite proxy (/api -> backend).
const BASE = "";

async function get<T>(path: string): Promise<T> {
  const res = await fetch(`${BASE}${path}`, { cache: "no-store" });
  if (!res.ok) throw new Error(`${path} -> ${res.status}`);
  return res.json();
}

async function post<T>(path: string): Promise<T> {
  const res = await fetch(`${BASE}${path}`, { method: "POST" });
  if (!res.ok) throw new Error(`${path} -> ${res.status}`);
  return res.json();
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
  products: () => get<Product[]>("/api/products?limit=50"),
  signals: (params = "?limit=100") => get<Signal[]>(`/api/signals${params}`),
  competitors: () => get<Competitor[]>("/api/competitors"),
  graph: () => get<Graph>("/api/graph?max_nodes=50&min_weight=0.05"),

  runPipeline: () => post<Record<string, unknown>>("/api/run?collect=true"),
  collect: () => post<Record<string, unknown>>("/api/collect"),
};
