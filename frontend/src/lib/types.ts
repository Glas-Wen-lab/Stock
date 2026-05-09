/* ── Shared TypeScript interfaces for Equity Intelligence ── */

export interface Company {
  id: string;
  name: string;
  ticker: string;
  exchange: string;
  cik: string;
  sector: string;
  industry: string;
  country: string;
  market_cap: number;
  is_public: number;
  description: string;
  website: string;
  logo_url: string | null;
  themes?: Theme[];
}

export interface Theme {
  id: string;
  name: string;
  description: string;
  color: string;
  relevance?: number;
}

export interface OHLCV {
  date: string;
  open: number;
  high: number;
  low: number;
  close: number;
  volume: number;
}

export interface Score {
  id: number;
  company_id: string;
  overall_score: number;
  quality: number;
  growth: number;
  balance_sheet: number;
  valuation: number;
  partner_leverage: number;
  trend_exposure: number;
  evidence_freshness: number;
  bull_case: string;
  bear_case: string;
  scored_at: string;
  name?: string;
  ticker?: string;
  sector?: string;
}

export interface Relationship {
  id: number;
  src_company_id: string;
  dst_company_id: string;
  relation_type: string;
  confidence: number;
  evidence_doc_id: string;
  evidence_text: string;
  recency_weight: number;
  materiality_weight: number;
  partner_name?: string;
  partner_ticker?: string;
  partner_sector?: string;
}

export interface PartnerGraph {
  nodes: GraphNode[];
  edges: GraphEdge[];
}

export interface GraphNode {
  id: string;
  name: string;
  ticker: string;
  sector: string;
  market_cap: number;
}

export interface GraphEdge {
  src_company_id: string;
  dst_company_id: string;
  relation_type: string;
  confidence: number;
  evidence_text: string;
}

export interface Filing {
  form: string;
  filing_date: string;
  accession: string;
  document: string;
  description: string;
  url: string;
}

export interface NewsItem {
  id: string;
  title: string;
  summary: string;
  url: string;
  source: string;
  published_at: string;
  sentiment_score: number;
  sentiment_label: string;
}

export interface WatchlistItem extends Company {
  added_at: string;
  notes: string | null;
}

export const RELATION_COLORS: Record<string, string> = {
  supplier: '#10B981',
  customer: '#3B82F6',
  distributor: '#F59E0B',
  platform: '#8B5CF6',
  licensing: '#EC4899',
  joint_venture: '#06B6D4',
  research_partner: '#14B8A6',
  investor: '#F97316',
  dependency: '#EF4444',
  competitor: '#6B7280',
};

export const SECTOR_COLORS: Record<string, string> = {
  'Semiconductors': '#06B6D4',
  'Manufacturing / Foundry': '#F59E0B',
  'Cloud / SaaS': '#3B82F6',
  'Consumer Electronics': '#10B981',
  'Software / OS': '#8B5CF6',
  'Automotive / EV': '#EC4899',
  'AI / ML': '#F97316',
};

export function formatMarketCap(mc: number): string {
  if (mc >= 1e12) return `$${(mc / 1e12).toFixed(1)}T`;
  if (mc >= 1e9) return `$${(mc / 1e9).toFixed(1)}B`;
  if (mc >= 1e6) return `$${(mc / 1e6).toFixed(1)}M`;
  return `$${mc.toLocaleString()}`;
}

export function formatScore(s: number): string {
  return (s * 100).toFixed(0);
}
