import { useState, useEffect } from 'react';
import { api } from '../lib/api';
import type { WatchlistItem, Company } from '../lib/types';

export default function Settings() {
  const [watchlist, setWatchlist] = useState<WatchlistItem[]>([]);
  const [companies, setCompanies] = useState<Company[]>([]);
  const [status, setStatus] = useState<{ status: string; version: string } | null>(null);
  const [providers, setProviders] = useState<Record<string, any> | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function load() {
      try {
        const [wl, c, h, p] = await Promise.all([
          api.watchlist.list(),
          api.companies.list(),
          api.health(),
          api.providers().catch(() => null),
        ]);
        setWatchlist(wl);
        setCompanies(c);
        setStatus(h as any);
        setProviders(p);
      } catch (e) { console.error(e); }
      setLoading(false);
    }
    load();
  }, []);

  const removeFromWatchlist = async (cid: string) => {
    await api.watchlist.remove(cid);
    setWatchlist(wl => wl.filter(w => w.id !== cid));
  };

  const addToWatchlist = async (cid: string) => {
    await api.watchlist.add(cid);
    const updated = await api.watchlist.list();
    setWatchlist(updated);
  };

  const refreshProviders = async () => {
    const p = await api.providers().catch(() => null);
    setProviders(p);
  };

  const unwatchedCompanies = companies.filter(c => !watchlist.some(w => w.id === c.id));

  return (
    <div className="fade-in">
      <h2 style={{ fontSize: 20, fontWeight: 700, marginBottom: 16 }}>Settings</h2>

      <div className="grid-2 gap-4">
        {/* System Status */}
        <div className="card">
          <div className="card-header"><h3>System Status</h3></div>
          <div className="card-body">
            {status ? (
              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 12 }}>
                <div>
                  <span className="text-xs text-secondary">Status</span><br />
                  <span className="badge badge-positive" style={{ marginTop: 4 }}>● {status.status}</span>
                </div>
                <div>
                  <span className="text-xs text-secondary">Version</span><br />
                  <strong className="text-sm text-mono">{status.version}</strong>
                </div>
                <div>
                  <span className="text-xs text-secondary">Backend</span><br />
                  <strong className="text-sm text-mono">localhost:8000</strong>
                </div>
                <div>
                  <span className="text-xs text-secondary">Frontend</span><br />
                  <strong className="text-sm text-mono">localhost:5173</strong>
                </div>
              </div>
            ) : <div className="loading-skeleton" style={{ height: 60 }} />}
          </div>
        </div>

        {/* Data Provider Status — LIVE */}
        <div className="card">
          <div className="card-header">
            <h3>Data Providers</h3>
            <button className="btn btn-sm" onClick={refreshProviders}>⟳ Refresh</button>
          </div>
          <div className="card-body">
            {providers ? (
              <div className="flex-col gap-3">
                {/* Moomoo OpenD */}
                <div style={{
                  padding: '10px 14px',
                  background: providers.moomoo?.available ? 'hsla(160,85%,45%,0.06)' : 'hsla(0,75%,55%,0.06)',
                  border: `1px solid ${providers.moomoo?.available ? 'hsla(160,85%,45%,0.2)' : 'hsla(0,75%,55%,0.2)'}`,
                  borderRadius: 'var(--radius-md)',
                }}>
                  <div className="flex items-center justify-between">
                    <div>
                      <div className="text-sm font-bold">Moomoo OpenD</div>
                      <div className="text-xs text-secondary">{providers.moomoo?.host}:{providers.moomoo?.port}</div>
                    </div>
                    <span className={`badge ${providers.moomoo?.available ? 'badge-positive' : 'badge-negative'}`}>
                      {providers.moomoo?.available ? '● Connected' : '● Disconnected'}
                    </span>
                  </div>
                  {providers.moomoo?.available && (
                    <div className="text-xs text-positive mt-2">Real-time quotes active — priority data source</div>
                  )}
                  {!providers.moomoo?.available && (
                    <div className="text-xs text-secondary mt-2">Start OpenD and log in to enable real-time data</div>
                  )}
                </div>

                {/* Alpha Vantage */}
                <div style={{
                  padding: '10px 14px',
                  background: 'hsla(160,85%,45%,0.06)',
                  border: '1px solid hsla(160,85%,45%,0.2)',
                  borderRadius: 'var(--radius-md)',
                }}>
                  <div className="flex items-center justify-between">
                    <div>
                      <div className="text-sm font-bold">Alpha Vantage</div>
                      <div className="text-xs text-secondary">{providers.alpha_vantage?.note}</div>
                    </div>
                    <span className="badge badge-positive">● Active</span>
                  </div>
                </div>

                {/* SEC EDGAR */}
                <div style={{
                  padding: '10px 14px',
                  background: 'hsla(160,85%,45%,0.06)',
                  border: '1px solid hsla(160,85%,45%,0.2)',
                  borderRadius: 'var(--radius-md)',
                }}>
                  <div className="flex items-center justify-between">
                    <div>
                      <div className="text-sm font-bold">SEC EDGAR</div>
                      <div className="text-xs text-secondary">{providers.sec_edgar?.note}</div>
                    </div>
                    <span className="badge badge-positive">● Active</span>
                  </div>
                </div>
              </div>
            ) : <div className="loading-skeleton" style={{ height: 120 }} />}
          </div>
        </div>

        {/* Watchlist Management */}
        <div className="card">
          <div className="card-header">
            <h3>Watchlist ({watchlist.length})</h3>
          </div>
          <div className="card-body" style={{ maxHeight: 300, overflowY: 'auto' }}>
            {watchlist.map(w => (
              <div key={w.id} className="flex items-center justify-between" style={{ padding: '6px 0', borderBottom: '1px solid var(--border)' }}>
                <span>
                  <strong className="text-mono">{w.ticker}</strong>
                  <span className="text-secondary text-sm" style={{ marginLeft: 8 }}>{w.name}</span>
                </span>
                <button className="btn btn-sm btn-danger" onClick={() => removeFromWatchlist(w.id)}>Remove</button>
              </div>
            ))}
          </div>
        </div>

        {/* Add Companies */}
        <div className="card">
          <div className="card-header"><h3>Add to Watchlist</h3></div>
          <div className="card-body" style={{ maxHeight: 300, overflowY: 'auto' }}>
            {unwatchedCompanies.map(c => (
              <div key={c.id} className="flex items-center justify-between" style={{ padding: '6px 0', borderBottom: '1px solid var(--border)' }}>
                <span>
                  <strong className="text-mono">{c.ticker}</strong>
                  <span className="text-secondary text-sm" style={{ marginLeft: 8 }}>{c.name}</span>
                </span>
                <button className="btn btn-sm btn-primary" onClick={() => addToWatchlist(c.id)}>+ Add</button>
              </div>
            ))}
            {unwatchedCompanies.length === 0 && <div className="text-secondary text-sm">All companies are in your watchlist</div>}
          </div>
        </div>
      </div>
    </div>
  );
}
