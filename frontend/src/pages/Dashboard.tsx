import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { api } from '../lib/api';
import type { WatchlistItem, Score, NewsItem } from '../lib/types';
import { formatMarketCap } from '../lib/types';

function MiniSparkline({ data, positive }: { data: number[]; positive: boolean }) {
  if (!data.length) return null;
  const min = Math.min(...data);
  const max = Math.max(...data);
  const range = max - min || 1;
  const w = 120, h = 36;
  const points = data.map((v, i) => `${(i / (data.length - 1)) * w},${h - ((v - min) / range) * h}`).join(' ');
  const color = positive ? 'var(--positive)' : 'var(--negative)';
  return (
    <svg width={w} height={h} viewBox={`0 0 ${w} ${h}`}>
      <polyline fill="none" stroke={color} strokeWidth="1.5" points={points} />
    </svg>
  );
}

export default function Dashboard() {
  const [watchlist, setWatchlist] = useState<WatchlistItem[]>([]);
  const [sparklines, setSparklines] = useState<Record<string, number[]>>({});
  const [scores, setScores] = useState<Score[]>([]);
  const [news, setNews] = useState<NewsItem[]>([]);
  const [loading, setLoading] = useState(true);
  const navigate = useNavigate();

  useEffect(() => {
    async function load() {
      try {
        const [wl, sc, nw] = await Promise.all([
          api.watchlist.list(),
          api.scores.list(),
          api.news.list(10),
        ]);
        setWatchlist(wl);
        setScores(sc);
        setNews(nw);
        // Load sparklines
        const sp: Record<string, number[]> = {};
        await Promise.all(wl.map(async (item) => {
          try { sp[item.id] = await api.prices.sparkline(item.id); } catch { sp[item.id] = []; }
        }));
        setSparklines(sp);
      } catch (e) { console.error(e); }
      setLoading(false);
    }
    load();
  }, []);

  if (loading) return (
    <div className="fade-in">
      <div className="grid-auto">
        {[1,2,3,4,5,6].map(i => (
          <div key={i} className="card" style={{ height: 160 }}>
            <div className="card-body">
              <div className="loading-skeleton" style={{ width: '60%', height: 20, marginBottom: 8 }} />
              <div className="loading-skeleton" style={{ width: '40%', height: 14, marginBottom: 16 }} />
              <div className="loading-skeleton" style={{ width: '80%', height: 36 }} />
            </div>
          </div>
        ))}
      </div>
    </div>
  );

  return (
    <div className="fade-in">
      {/* Watchlist */}
      <div className="flex items-center justify-between mb-4">
        <h2 style={{ fontSize: 20, fontWeight: 700 }}>Watchlist</h2>
        <span className="text-secondary text-sm">{watchlist.length} companies tracked</span>
      </div>
      <div className="grid-auto mb-4">
        {watchlist.map((item, idx) => {
          const sl = sparklines[item.id] || [];
          const lastPrice = sl[sl.length - 1] || 0;
          const prevPrice = sl[sl.length - 2] || lastPrice;
          const change = lastPrice - prevPrice;
          const changePct = prevPrice ? ((change / prevPrice) * 100) : 0;
          const positive = change >= 0;
          return (
            <div
              key={item.id}
              className="card company-card"
              style={{ animationDelay: `${idx * 50}ms` }}
              onClick={() => navigate(`/company/${item.id}`)}
            >
              <div className="card-body">
                <div className="flex items-center justify-between">
                  <div>
                    <div className="ticker">{item.ticker}</div>
                    <div className="company-name">{item.name}</div>
                  </div>
                  <span className="badge badge-sector">{item.sector}</span>
                </div>
                <div className="price-row">
                  <span className="price">${lastPrice.toFixed(2)}</span>
                  <span className={`change ${positive ? 'text-positive' : 'text-negative'}`}>
                    {positive ? '+' : ''}{changePct.toFixed(2)}%
                  </span>
                </div>
                <div className="sparkline-container">
                  <MiniSparkline data={sl} positive={positive} />
                </div>
              </div>
            </div>
          );
        })}
      </div>

      {/* Scores & News side by side */}
      <div className="grid-2 gap-4">
        {/* Top Scores */}
        <div className="card">
          <div className="card-header">
            <h3>Top Investment Scores</h3>
          </div>
          <div className="card-body" style={{ padding: 0 }}>
            <table className="data-table">
              <thead>
                <tr>
                  <th>Company</th>
                  <th>Sector</th>
                  <th>Score</th>
                </tr>
              </thead>
              <tbody>
                {scores.slice(0, 8).map(s => (
                  <tr key={s.company_id} style={{ cursor: 'pointer' }} onClick={() => navigate(`/company/${s.company_id}`)}>
                    <td>
                      <strong className="text-mono">{s.ticker}</strong>
                      <span className="text-secondary" style={{ marginLeft: 6 }}>{s.name}</span>
                    </td>
                    <td><span className="badge badge-sector">{s.sector}</span></td>
                    <td>
                      <span className="text-mono font-bold" style={{
                        color: s.overall_score > 0.7 ? 'var(--positive)' : s.overall_score > 0.5 ? 'var(--accent-amber)' : 'var(--negative)'
                      }}>
                        {(s.overall_score * 100).toFixed(0)}
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>

        {/* Recent News */}
        <div className="card">
          <div className="card-header">
            <h3>Recent News</h3>
          </div>
          <div className="card-body flex-col gap-2" style={{ maxHeight: 380, overflowY: 'auto' }}>
            {news.map(n => (
              <div key={n.id} style={{ padding: '8px 0', borderBottom: '1px solid var(--border)' }}>
                <div className="flex items-center gap-2 mb-2">
                  <span className={`badge ${n.sentiment_label === 'positive' ? 'badge-positive' : n.sentiment_label === 'negative' ? 'badge-negative' : ''}`}>
                    {n.sentiment_label}
                  </span>
                  <span className="text-xs text-secondary">{n.source} · {n.published_at}</span>
                </div>
                <div style={{ fontSize: 13, fontWeight: 500 }}>{n.title}</div>
                <div className="text-secondary text-sm mt-2">{n.summary}</div>
              </div>
            ))}
            {news.length === 0 && (
              <div className="empty-state">
                <span className="empty-icon">📰</span>
                <h3>No news yet</h3>
                <p>News will appear after ingestion runs</p>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
