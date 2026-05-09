import { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import Plot from 'react-plotly.js';
import { api } from '../lib/api';
import type { Company, OHLCV, Score, Relationship, Filing, NewsItem, Theme } from '../lib/types';
import { formatMarketCap, RELATION_COLORS } from '../lib/types';

function ScoreBar({ label, value }: { label: string; value: number }) {
  const pct = Math.round(value * 100);
  const color = pct > 70 ? 'var(--positive)' : pct > 50 ? 'var(--accent-amber)' : 'var(--negative)';
  return (
    <div className="score-bar-wrap">
      <span className="score-bar-label">{label}</span>
      <div className="score-bar-track">
        <div className="score-bar-fill" style={{ width: `${pct}%`, background: color }} />
      </div>
      <span className="score-bar-value">{pct}</span>
    </div>
  );
}

export default function CompanyDetail() {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const [company, setCompany] = useState<(Company & { themes: Theme[] }) | null>(null);
  const [prices, setPrices] = useState<OHLCV[]>([]);
  const [score, setScore] = useState<Score | null>(null);
  const [partners, setPartners] = useState<{ outgoing: Relationship[]; incoming: Relationship[] }>({ outgoing: [], incoming: [] });
  const [filings, setFilings] = useState<Filing[]>([]);
  const [news, setNews] = useState<NewsItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [inWatchlist, setInWatchlist] = useState(false);

  useEffect(() => {
    if (!id) return;
    async function load() {
      try {
        const [c, p, s, pr, f, n, wl] = await Promise.all([
          api.companies.get(id!),
          api.prices.history(id!, 180),
          api.scores.get(id!).catch(() => null),
          api.partners.get(id!),
          api.filings.get(id!),
          api.news.forCompany(id!),
          api.watchlist.list(),
        ]);
        setCompany(c);
        setPrices(p);
        setScore(s);
        setPartners(pr);
        setFilings(f);
        setNews(n);
        setInWatchlist(wl.some(w => w.id === id));
      } catch (e) { console.error(e); }
      setLoading(false);
    }
    load();
  }, [id]);

  const toggleWatchlist = async () => {
    if (!id) return;
    if (inWatchlist) {
      await api.watchlist.remove(id);
      setInWatchlist(false);
    } else {
      await api.watchlist.add(id);
      setInWatchlist(true);
    }
  };

  if (loading) return (
    <div className="fade-in">
      <div className="loading-skeleton" style={{ width: 200, height: 24, marginBottom: 16 }} />
      <div className="loading-skeleton" style={{ width: '100%', height: 350, marginBottom: 16 }} />
      <div className="grid-2"><div className="loading-skeleton" style={{ height: 200 }} /><div className="loading-skeleton" style={{ height: 200 }} /></div>
    </div>
  );

  if (!company) return <div className="error-state">Company not found</div>;

  const lastPrice = prices.length ? prices[prices.length - 1].close : 0;
  const prevPrice = prices.length > 1 ? prices[prices.length - 2].close : lastPrice;
  const change = lastPrice - prevPrice;
  const changePct = prevPrice ? (change / prevPrice * 100) : 0;
  const positive = change >= 0;

  return (
    <div className="fade-in">
      {/* Header */}
      <div className="flex items-center justify-between mb-4">
        <div>
          <div className="flex items-center gap-3">
            <h2 style={{ fontSize: 24, fontWeight: 800 }}>
              <span className="text-mono">{company.ticker}</span>
            </h2>
            <span className="badge badge-sector">{company.sector}</span>
            {company.themes?.map(t => (
              <span key={t.id} className="badge" style={{ background: `${t.color}20`, color: t.color, border: `1px solid ${t.color}40` }}>
                {t.name}
              </span>
            ))}
          </div>
          <div className="text-secondary mt-2">{company.name} · {company.exchange} · {formatMarketCap(company.market_cap)}</div>
        </div>
        <div className="flex gap-2">
          <button className={`btn ${inWatchlist ? 'btn-danger' : 'btn-primary'}`} onClick={toggleWatchlist}>
            {inWatchlist ? '✕ Remove' : '★ Watch'}
          </button>
        </div>
      </div>

      {/* Price & Chart */}
      <div className="flex items-center gap-4 mb-3">
        <span style={{ fontSize: 32, fontWeight: 800, fontFamily: 'var(--font-mono)' }}>${lastPrice.toFixed(2)}</span>
        <span className={`text-mono font-bold ${positive ? 'text-positive' : 'text-negative'}`} style={{ fontSize: 16 }}>
          {positive ? '▲' : '▼'} {Math.abs(change).toFixed(2)} ({positive ? '+' : ''}{changePct.toFixed(2)}%)
        </span>
      </div>

      {prices.length > 0 && (
        <div className="card mb-4">
          <div className="card-body" style={{ padding: 8 }}>
            <Plot
              data={[{
                type: 'candlestick',
                x: prices.map(p => p.date),
                open: prices.map(p => p.open),
                high: prices.map(p => p.high),
                low: prices.map(p => p.low),
                close: prices.map(p => p.close),
                increasing: { line: { color: '#10B981' }, fillcolor: '#10B98140' },
                decreasing: { line: { color: '#EF4444' }, fillcolor: '#EF444440' },
              }]}
              layout={{
                height: 350,
                margin: { t: 10, b: 30, l: 50, r: 20 },
                paper_bgcolor: 'transparent',
                plot_bgcolor: 'transparent',
                font: { family: 'Inter', color: '#9CA3AF', size: 11 },
                xaxis: {
                  rangeslider: { visible: false },
                  gridcolor: 'hsla(222,30%,25%,0.3)',
                  linecolor: 'transparent',
                },
                yaxis: {
                  gridcolor: 'hsla(222,30%,25%,0.3)',
                  linecolor: 'transparent',
                  side: 'right',
                },
                dragmode: 'zoom',
              }}
              config={{ responsive: true, displayModeBar: true, modeBarButtonsToRemove: ['lasso2d', 'select2d'] }}
              style={{ width: '100%' }}
            />
          </div>
        </div>
      )}

      {/* Score + Partners + Info */}
      <div className="grid-3 gap-4 mb-4">
        {/* Score Panel */}
        <div className="card">
          <div className="card-header"><h3>Investment Score</h3></div>
          <div className="card-body">
            {score ? (
              <>
                <div className="flex items-center justify-between mb-3">
                  <span className="text-secondary">Overall</span>
                  <span className="text-mono font-bold" style={{
                    fontSize: 28,
                    color: score.overall_score > 0.7 ? 'var(--positive)' : score.overall_score > 0.5 ? 'var(--accent-amber)' : 'var(--negative)'
                  }}>
                    {(score.overall_score * 100).toFixed(0)}
                  </span>
                </div>
                <ScoreBar label="Business Quality" value={score.quality} />
                <ScoreBar label="Growth" value={score.growth} />
                <ScoreBar label="Balance Sheet" value={score.balance_sheet} />
                <ScoreBar label="Valuation" value={score.valuation} />
                <ScoreBar label="Partner Leverage" value={score.partner_leverage} />
                <ScoreBar label="Trend Exposure" value={score.trend_exposure} />
                <ScoreBar label="Evidence Fresh." value={score.evidence_freshness} />
                <div className="mt-4">
                  <div className="text-xs text-secondary mb-2">🐂 Bull Case</div>
                  <div className="text-sm">{score.bull_case}</div>
                  <div className="text-xs text-secondary mb-2 mt-2">🐻 Bear Case</div>
                  <div className="text-sm">{score.bear_case}</div>
                </div>
              </>
            ) : <div className="empty-state"><p>No score data</p></div>}
          </div>
        </div>

        {/* Partners */}
        <div className="card">
          <div className="card-header">
            <h3>Partner Relationships</h3>
            <button className="btn btn-sm" onClick={() => navigate('/partners')}>View Graph →</button>
          </div>
          <div className="card-body" style={{ maxHeight: 460, overflowY: 'auto' }}>
            {[...partners.outgoing, ...partners.incoming].map((r, i) => (
              <div key={i} style={{ padding: '8px 0', borderBottom: '1px solid var(--border)', cursor: 'pointer' }}
                   onClick={() => navigate(`/company/${r.partner_name ? (r.src_company_id === id ? r.dst_company_id : r.src_company_id) : ''}`)}>
                <div className="flex items-center gap-2">
                  <span className="badge" style={{
                    background: `${RELATION_COLORS[r.relation_type] || '#6B7280'}20`,
                    color: RELATION_COLORS[r.relation_type] || '#6B7280',
                    border: `1px solid ${RELATION_COLORS[r.relation_type] || '#6B7280'}40`,
                  }}>
                    {r.relation_type}
                  </span>
                  <strong className="text-mono text-sm">{r.partner_ticker || ''}</strong>
                  <span className="text-secondary text-sm">{r.partner_name || ''}</span>
                </div>
                <div className="text-xs text-secondary mt-2" style={{ lineHeight: 1.4 }}>{r.evidence_text}</div>
              </div>
            ))}
            {partners.outgoing.length === 0 && partners.incoming.length === 0 && (
              <div className="empty-state"><p>No partner data</p></div>
            )}
          </div>
        </div>

        {/* Company Info */}
        <div className="card">
          <div className="card-header"><h3>Company Info</h3></div>
          <div className="card-body">
            <div className="text-sm mb-3" style={{ lineHeight: 1.6 }}>{company.description}</div>
            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 8 }}>
              <div><span className="text-xs text-secondary">Exchange</span><br/><strong className="text-sm">{company.exchange}</strong></div>
              <div><span className="text-xs text-secondary">Sector</span><br/><strong className="text-sm">{company.sector}</strong></div>
              <div><span className="text-xs text-secondary">Industry</span><br/><strong className="text-sm">{company.industry}</strong></div>
              <div><span className="text-xs text-secondary">Country</span><br/><strong className="text-sm">{company.country}</strong></div>
              <div><span className="text-xs text-secondary">Market Cap</span><br/><strong className="text-sm">{formatMarketCap(company.market_cap)}</strong></div>
              <div><span className="text-xs text-secondary">CIK</span><br/><strong className="text-sm text-mono">{company.cik}</strong></div>
            </div>
            {company.website && (
              <a href={company.website} target="_blank" rel="noreferrer" className="btn btn-sm mt-4 w-full" style={{ justifyContent: 'center' }}>
                🌐 Website
              </a>
            )}
          </div>
        </div>
      </div>

      {/* Filings & News */}
      <div className="grid-2 gap-4">
        <div className="card">
          <div className="card-header"><h3>Recent Filings</h3></div>
          <div className="card-body" style={{ maxHeight: 300, overflowY: 'auto', padding: 0 }}>
            {filings.length > 0 ? (
              <table className="data-table">
                <thead><tr><th>Type</th><th>Date</th><th>Description</th></tr></thead>
                <tbody>
                  {filings.slice(0, 15).map((f, i) => (
                    <tr key={i}>
                      <td><span className="badge badge-sector">{f.form}</span></td>
                      <td className="text-mono text-sm">{f.filing_date}</td>
                      <td className="text-sm">{f.description || f.document || '—'}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            ) : <div className="empty-state"><p>No filings loaded yet</p></div>}
          </div>
        </div>
        <div className="card">
          <div className="card-header"><h3>Company News</h3></div>
          <div className="card-body" style={{ maxHeight: 300, overflowY: 'auto' }}>
            {news.length > 0 ? news.map(n => (
              <div key={n.id} style={{ padding: '8px 0', borderBottom: '1px solid var(--border)' }}>
                <div className="flex items-center gap-2 mb-2">
                  <span className={`badge ${n.sentiment_label === 'positive' ? 'badge-positive' : 'badge-negative'}`}>{n.sentiment_label}</span>
                  <span className="text-xs text-secondary">{n.published_at}</span>
                </div>
                <div className="text-sm font-bold">{n.title}</div>
                <div className="text-xs text-secondary mt-2">{n.summary}</div>
              </div>
            )) : <div className="empty-state"><p>No news for this company</p></div>}
          </div>
        </div>
      </div>
    </div>
  );
}
