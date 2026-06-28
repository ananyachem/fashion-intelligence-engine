export interface Overview {
  total_signals: number;
  normalized_signals: number;
  emerging_trends: number;
  top_categories: { category: string; count: number }[];
  top_aesthetic: string | null;
  top_color: string | null;
  opportunities: number;
  products: number;
  competitors: number;
  ai_enabled: boolean;
  live_collectors: boolean;
  platforms: string[];
}

export interface Trend {
  id: string;
  level: string;
  label: string;
  mention_frequency: number;
  growth_rate: number;
  engagement_velocity: number;
  search_interest: number;
  cross_platform_presence: number;
  inverse_competition_density: number;
  novelty_score: number;
  trend_score: number;
  trend_stage: "early" | "rising" | "peak" | "declining";
  computed_at: string;
}

export interface Opportunity {
  id: string;
  title: string;
  product_type: string | null;
  category: string | null;
  aesthetic: string | null;
  primary_color: string | null;
  fabric: string | null;
  target_audience: string | null;
  price_min: number;
  price_max: number;
  demand_score: number;
  competition_score: number;
  trend_stage: string;
  estimated_time_to_peak_weeks: number;
  confidence_score: number;
  opportunity_score: number;
  components: Record<string, string>;
  rationale: string | null;
}

export interface Product {
  id: string;
  opportunity_id: string | null;
  name: string;
  description: string | null;
  design_spec: Record<string, unknown>;
  color_palette: string[];
  fabric_recommendations: string[];
  fit_recommendations: string | null;
  manufacturing_notes: string | null;
  target_audience: string | null;
  instagram_caption: string | null;
  tiktok_hook: string | null;
  seo_keywords: string[];
  shopify_description: string | null;
  photoshoot_prompts: string[];
  source: string;
}

export interface Signal {
  id: string;
  platform: string;
  text: string;
  category: string;
  keywords: string[];
  timestamp: string;
  engagement_score: number;
  region: string;
  attributes: Record<string, string | number | null> | null;
}

export interface Competitor {
  id: string;
  name: string;
  new_product_frequency: number;
  product_count: number;
  color_usage: Record<string, number>;
  aesthetic_focus: Record<string, number>;
  pricing_bands: Record<string, number>;
  saturation_score: number;
}

export interface GraphNode {
  id: string;
  name: string;
  node_type: string;
  mention_count: number;
}
export interface GraphEdge {
  source: string;
  target: string;
  weight: number;
  cooccurrence_count: number;
}
export interface Graph {
  nodes: GraphNode[];
  edges: GraphEdge[];
}
