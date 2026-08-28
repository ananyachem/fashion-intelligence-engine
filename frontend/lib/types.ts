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

export interface RegionInsight {
  region: string;
  signals: number;
  avg_engagement: number;
}

export interface GenderInsight {
  target_gender: string;
  signals: number;
  avg_engagement: number;
}

export interface TimeSeriesPoint {
  period: string;
  signals: number;
  avg_engagement: number;
}

export interface DemographicSegment {
  aesthetic: string;
  trend_score: number;
  trend_stage: string;
  age_range: string;
  age_bracket: string;
  gender: string;
  spend: string;
  platforms: string[];
  region_skew: string[];
  summary: string;
  by_age: { bracket: string; weight_pct: number }[];
  by_gender: { gender: string; weight_pct: number }[];
  by_platform: { platform: string; weight_pct: number }[];
}

export interface DemographicBreakdown {
  by_age: { bracket: string; weight_pct: number }[];
  by_gender: { gender: string; weight_pct: number }[];
  by_platform: { platform: string; weight_pct: number }[];
  segments: DemographicSegment[];
}

export interface DailyDrop {
  product_id: string;
  opportunity_id: string | null;
  name: string;
  title: string;
  aesthetic: string | null;
  primary_color: string | null;
  category: string | null;
  trend_stage: string;
  opportunity_score: number;
  estimated_time_to_peak_weeks: number;
  blank_product: string | null;
  print_method: string | null;
  print_placement: string | null;
  art_prompt: string | null;
  suggested_retail: number | null;
  profit_per_unit: number | null;
  margin: number | null;
  demographic: {
    age?: string;
    age_range?: string;
    age_bracket?: string;
    gender?: string;
    platforms?: string[];
    region_skew?: string[];
    summary?: string;
  };
  shopify_description: string | null;
  instagram_caption: string | null;
  tiktok_hook: string | null;
}

export interface ValidationVerdict {
  status: "validated" | "emerging" | "unconfirmed" | "noise";
  confidence: number;
  corroborating_platforms: number;
  live_platforms: number;
  live_ratio: number;
  supporting_signals: number;
  reasons: string[];
}

export type OpportunityDecisionStatus = "reviewed" | "shortlisted" | "approved" | "rejected";

export interface OpportunityDecision {
  status: OpportunityDecisionStatus | "converted";
  notes: string | null;
  converted_product_id: string | null;
  created_at: string;
  updated_at: string;
}

export interface OpportunityEvidenceSignal {
  id: string;
  platform: string;
  text: string;
  timestamp: string;
  engagement_score: number;
  provenance: string;
  source_url: string | null;
}

export interface OpportunityEvidence {
  opportunity_id: string;
  title: string;
  validation: ValidationVerdict | null;
  limitations: string[];
  signals: OpportunityEvidenceSignal[];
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
  components: Record<string, unknown> & { _validation?: ValidationVerdict };
  rationale: string | null;
  decision: OpportunityDecision | null;
}

export interface CollectorHealth {
  platform: string;
  provenance: string;
  live: boolean;
  count: number;
  ok: boolean;
  error: string | null;
  duration_ms: number;
  ran_at: string;
}

export interface CollectorSummary {
  collectors: number;
  live: number;
  fallback: number;
  live_pct: number;
  strict_live: boolean;
  live_collectors_enabled: boolean;
}

export interface TrendValidation {
  level: string;
  label: string;
  status: "validated" | "emerging" | "unconfirmed" | "noise";
  confidence: number;
  corroborating_platforms: number;
  live_platforms: number;
  supporting_signals: number;
  live_ratio: number;
  sustained: boolean;
  reasons: string[];
  computed_at: string;
}

export interface ValidationSummary {
  validated: number;
  emerging: number;
  unconfirmed: number;
  noise: number;
  total: number;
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
