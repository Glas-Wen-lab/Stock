import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { api } from '../lib/api';
import type { Company, Filing, NewsItem } from '../lib/types';

export default function FilingsNews() {
  const [companies, setCompanies] = useState<Company[]>([]);
  const [selectedCompany, setSelectedCompany] = useState<string>('');
  const [filings, setFilings] = useState<Filing[]>([]);
  const [news, setNews] = useState<NewsItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [tab, setTab] = useState<'filings' | 'news'>('filings');
  const navigate = useNavigate();

  useEffect(() => {
    async function load() {
      try {
        const [c, n] = await Promise.all([api.companies.list(), api.news.list(30)]);
        setCompanies(c);
        setNews(n);
        if (c.length > 0) {
          setSelectedCompany(c[0].id);
          const f = await api.filings.get(c[0].id);
          setFilings(f);
        }
      } catch (e) { console.error(e); }
      setLoading(false);
    }
    load();
  }, []);

  const handleCompanyChange = async (cid: string) => {
    setSelectedCompany(cid);
    setLoading(true);
    try {
      const f = await api.filings.get(cid);
      setFilings(f);
    } catch { setFilings([]); }
    setLoading(false);
  };

  return (
    <div className="fade-in">
      <div className="flex items-center justify-between mb-4">
        <h2 style={{ fontSize: 20, fontWeight: 700 }}>Filings & News</h2>
        <div className="flex gap-2">
          <button className={`btn btn-sm ${tab === 'filings' ? 'btn-primary' : ''}`} onClick={() => setTab('filings')}>📄 Filings</button>
          <button className={`btn btn-sm ${tab === 'news' ? 'btn-primary' : ''}`} onClick={() => setTab('news')}>📰 News</button>
        </div>
      </div>

      {tab === 'filings' && (
        <>
          <div className="flex items-center gap-3 mb-4">
            <span className="text-sm text-secondary">Company:</span>
            <select
              value={selectedCompany}
              onChange={e => handleCompanyChange(e.target.value)}
              style={{
                padding: '6px 12px', background: 'var(--bg-tertiary)', border: '1px solid var(--border)',
                borderRadius: 'var(--radius-md)', color: 'var(--text-primary)', fontFamily: 'var(--font-sans)',
                fontSize: 13, outline: 'none',
              }}
            >
              {companies.map(c => <option key={c.id} value={c.id}>{c.ticker} — {c.name}</option>)}
            </select>
          </div>
          <div className="card">
            <div className="card-body" style={{ padding: 0 }}>
              {filings.length > 0 ? (
                <table className="data-table">
                  <thead>
                    <tr><th>Form</th><th>Date</th><th>Description</th><th>Link</th></tr>
                  </thead>
                  <tbody>
                    {filings.map((f, i) => (
                      <tr key={i}>
                        <td><span className="badge badge-sector">{f.form}</span></td>
                        <td className="text-mono text-sm">{f.filing_date}</td>
                        <td className="text-sm">{f.description || '—'}</td>
                        <td>{f.url ? <a href={f.url} target="_blank" rel="noreferrer" className="btn btn-sm">Open →</a> : '—'}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              ) : (
                <div className="empty-state">
                  <span className="empty-icon">📄</span>
                  <h3>No filings found</h3>
                  <p>{loading ? 'Loading...' : 'Try selecting a different company or check CIK'}</p>
                </div>
              )}
            </div>
          </div>
        </>
      )}

      {tab === 'news' && (
        <div className="card">
          <div className="card-body">
            {news.length > 0 ? news.map(n => (
              <div key={n.id} style={{ padding: '12px 0', borderBottom: '1px solid var(--border)' }}>
                <div className="flex items-center gap-2 mb-2">
                  <span className={`badge ${n.sentiment_label === 'positive' ? 'badge-positive' : n.sentiment_label === 'negative' ? 'badge-negative' : ''}`}>
                    {n.sentiment_label}
                  </span>
                  <span className="text-xs text-secondary">{n.source} · {n.published_at}</span>
                </div>
                <div style={{ fontSize: 14, fontWeight: 600 }}>{n.title}</div>
                <div className="text-secondary text-sm mt-2">{n.summary}</div>
              </div>
            )) : (
              <div className="empty-state">
                <span className="empty-icon">📰</span>
                <h3>No news yet</h3>
                <p>News will appear after ingestion runs</p>
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
