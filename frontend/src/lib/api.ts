/* ── API client for Equity Intelligence backend ── */

const BASE = 'http://localhost:8000';

async function fetchJSON<T>(path: string): Promise<T> {
  const res = await fetch(`${BASE}${path}`);
  if (!res.ok) throw new Error(`API error: ${res.status} ${res.statusText}`);
  return res.json();
}

async function postJSON<T>(path: string, body?: unknown): Promise<T> {
  const res = await fetch(`${BASE}${path}`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: body ? JSON.stringify(body) : undefined,
  });
  if (!res.ok) throw new Error(`API error: ${res.status}`);
  return res.json();
}

async function deleteJSON<T>(path: string): Promise<T> {
  const res = await fetch(`${BASE}${path}`, { method: 'DELETE' });
  if (!res.ok) throw new Error(`API error: ${res.status}`);
  return res.json();
}

import type { Company, OHLCV, Score, PartnerGraph, Filing, NewsItem, WatchlistItem, Theme } from './types';

export const api = {
  health: () => fetchJSON<{ status: string }>('/health'),
  providers: () => fetchJSON<Record<string, any>>('/health/providers'),
  companies: {
    list: (sector?: string) => fetchJSON<Company[]>(`/api/companies${sector ? `?sector=${sector}` : ''}`),
    get: (id: string) => fetchJSON<Company & { themes: Theme[] }>(`/api/companies/${id}`),
  },
  prices: {
    history: (id: string, days = 180) => fetchJSON<OHLCV[]>(`/api/prices/${id}?days=${days}`),
    sparkline: (id: string) => fetchJSON<number[]>(`/api/prices/${id}/sparkline`),
    quote: (id: string) => fetchJSON<Record<string, unknown>>(`/api/prices/${id}/quote`),
  },
  filings: {
    get: (id: string, type?: string) => fetchJSON<Filing[]>(`/api/filings/${id}${type ? `?doc_type=${type}` : ''}`),
  },
  news: {
    list: (limit = 20) => fetchJSON<NewsItem[]>(`/api/news?limit=${limit}`),
    forCompany: (id: string) => fetchJSON<NewsItem[]>(`/api/news/${id}`),
  },
  partners: {
    get: (id: string) => fetchJSON<{ outgoing: any[]; incoming: any[] }>(`/api/partners/${id}`),
    graph: () => fetchJSON<PartnerGraph>('/api/partners'),
  },
  scores: {
    get: (id: string) => fetchJSON<Score>(`/api/scores/${id}`),
    list: () => fetchJSON<Score[]>('/api/scores'),
  },
  watchlist: {
    list: () => fetchJSON<WatchlistItem[]>('/api/watchlist'),
    add: (id: string) => postJSON(`/api/watchlist/${id}`),
    remove: (id: string) => deleteJSON(`/api/watchlist/${id}`),
  },
  search: (q: string) => fetchJSON<{ results: Company[] }>(`/api/search?q=${encodeURIComponent(q)}`),
  themes: () => fetchJSON<Theme[]>('/api/themes'),
};
