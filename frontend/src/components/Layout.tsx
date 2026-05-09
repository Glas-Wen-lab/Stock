import { NavLink, Outlet, useNavigate } from 'react-router-dom';
import { useState, useEffect, useRef } from 'react';
import { api } from '../lib/api';
import type { Company } from '../lib/types';

const NAV_ITEMS = [
  { to: '/', icon: '📊', label: 'Dashboard' },
  { to: '/partners', icon: '🔗', label: 'Partner Graph' },
  { to: '/filings', icon: '📄', label: 'Filings & News' },
  { to: '/settings', icon: '⚙️', label: 'Settings' },
];

export default function Layout() {
  const [searchQuery, setSearchQuery] = useState('');
  const [searchResults, setSearchResults] = useState<Company[]>([]);
  const [showResults, setShowResults] = useState(false);
  const searchRef = useRef<HTMLDivElement>(null);
  const navigate = useNavigate();

  useEffect(() => {
    if (searchQuery.length < 1) { setSearchResults([]); return; }
    const timer = setTimeout(async () => {
      try {
        const data = await api.search(searchQuery);
        setSearchResults(data.results);
        setShowResults(true);
      } catch { setSearchResults([]); }
    }, 200);
    return () => clearTimeout(timer);
  }, [searchQuery]);

  useEffect(() => {
    const handler = (e: MouseEvent) => {
      if (searchRef.current && !searchRef.current.contains(e.target as Node)) {
        setShowResults(false);
      }
    };
    document.addEventListener('mousedown', handler);
    return () => document.removeEventListener('mousedown', handler);
  }, []);

  return (
    <div className="app-layout">
      <aside className="sidebar">
        <div className="sidebar-logo">
          <div className="logo-icon">EI</div>
          <h1>Equity Intel</h1>
        </div>
        <nav className="sidebar-nav">
          {NAV_ITEMS.map(item => (
            <NavLink
              key={item.to}
              to={item.to}
              end={item.to === '/'}
              className={({ isActive }) => `nav-link ${isActive ? 'active' : ''}`}
            >
              <span className="nav-icon">{item.icon}</span>
              {item.label}
            </NavLink>
          ))}
        </nav>
        <div className="sidebar-footer">
          Equity Intelligence v0.1 · Local-first
        </div>
      </aside>
      <main className="main-content">
        <header className="page-header">
          <div />
          <div className="search-bar" ref={searchRef}>
            <span className="search-icon">🔍</span>
            <input
              id="global-search"
              type="text"
              placeholder="Search companies..."
              value={searchQuery}
              onChange={e => setSearchQuery(e.target.value)}
              onFocus={() => searchResults.length > 0 && setShowResults(true)}
            />
            {showResults && searchResults.length > 0 && (
              <div className="search-results">
                {searchResults.map(c => (
                  <div
                    key={c.id}
                    className="search-result-item"
                    onClick={() => {
                      navigate(`/company/${c.id}`);
                      setSearchQuery('');
                      setShowResults(false);
                    }}
                  >
                    <span>
                      <strong className="text-mono">{c.ticker}</strong>{' '}
                      <span className="text-secondary">{c.name}</span>
                    </span>
                    <span className="badge badge-sector">{c.sector}</span>
                  </div>
                ))}
              </div>
            )}
          </div>
        </header>
        <div className="page-body">
          <Outlet />
        </div>
      </main>
    </div>
  );
}
