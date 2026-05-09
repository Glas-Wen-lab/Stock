-- Equity Intelligence App — Initial Schema
-- All canonical data lives here. Vector stores are supplementary.

-- ── Companies ───────────────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS companies (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    ticker TEXT,
    exchange TEXT,
    cik TEXT,
    sector TEXT,
    industry TEXT,
    country TEXT DEFAULT 'US',
    market_cap REAL,
    is_public INTEGER DEFAULT 1,
    description TEXT,
    website TEXT,
    logo_url TEXT,
    created_at TEXT DEFAULT (datetime('now')),
    updated_at TEXT DEFAULT (datetime('now'))
);

CREATE INDEX IF NOT EXISTS idx_companies_ticker ON companies(ticker);
CREATE INDEX IF NOT EXISTS idx_companies_sector ON companies(sector);

-- ── Company Aliases ─────────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS company_aliases (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    company_id TEXT NOT NULL REFERENCES companies(id),
    alias TEXT NOT NULL,
    alias_type TEXT DEFAULT 'name', -- ticker, former_name, brand, abbreviation
    created_at TEXT DEFAULT (datetime('now'))
);

CREATE INDEX IF NOT EXISTS idx_aliases_company ON company_aliases(company_id);

-- ── Documents ───────────────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS documents (
    id TEXT PRIMARY KEY,
    company_id TEXT REFERENCES companies(id),
    doc_type TEXT NOT NULL, -- 10-K, 10-Q, 8-K, S-1, F-1, earnings, news, ir_page
    title TEXT,
    url TEXT,
    filed_date TEXT,
    content_text TEXT,
    content_hash TEXT,
    source TEXT, -- edgar, alpha_vantage, moomoo, crawl
    created_at TEXT DEFAULT (datetime('now'))
);

CREATE INDEX IF NOT EXISTS idx_documents_company ON documents(company_id);
CREATE INDEX IF NOT EXISTS idx_documents_type ON documents(doc_type);

-- ── Entity Mentions ─────────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS mentions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    document_id TEXT NOT NULL REFERENCES documents(id),
    company_id TEXT REFERENCES companies(id),
    mention_text TEXT NOT NULL,
    start_offset INTEGER,
    end_offset INTEGER,
    confidence REAL DEFAULT 1.0,
    created_at TEXT DEFAULT (datetime('now'))
);

-- ── Relationships (Partner Graph Edges) ─────────────────────────────

CREATE TABLE IF NOT EXISTS relationships (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    src_company_id TEXT NOT NULL REFERENCES companies(id),
    dst_company_id TEXT NOT NULL REFERENCES companies(id),
    relation_type TEXT NOT NULL, -- supplier, customer, distributor, platform, licensing, joint_venture, research_partner, investor, dependency, competitor
    confidence REAL DEFAULT 0.5,
    evidence_doc_id TEXT REFERENCES documents(id),
    evidence_text TEXT,
    recency_weight REAL DEFAULT 1.0,
    materiality_weight REAL DEFAULT 1.0,
    discovered_at TEXT DEFAULT (datetime('now')),
    updated_at TEXT DEFAULT (datetime('now'))
);

CREATE INDEX IF NOT EXISTS idx_rel_src ON relationships(src_company_id);
CREATE INDEX IF NOT EXISTS idx_rel_dst ON relationships(dst_company_id);

-- ── Benefit Edges ───────────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS benefit_edges (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    beneficiary_company_id TEXT NOT NULL REFERENCES companies(id),
    source_company_id TEXT NOT NULL REFERENCES companies(id),
    trend TEXT NOT NULL, -- e.g. "AI acceleration", "EV adoption"
    rationale TEXT,
    confidence REAL DEFAULT 0.5,
    evidence_doc_id TEXT REFERENCES documents(id),
    created_at TEXT DEFAULT (datetime('now'))
);

-- ── Themes ──────────────────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS themes (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
    description TEXT,
    color TEXT -- hex color for UI
);

CREATE TABLE IF NOT EXISTS company_themes (
    company_id TEXT NOT NULL REFERENCES companies(id),
    theme_id TEXT NOT NULL REFERENCES themes(id),
    relevance REAL DEFAULT 0.5,
    PRIMARY KEY (company_id, theme_id)
);

-- ── Investment Scores ───────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS scores (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    company_id TEXT NOT NULL REFERENCES companies(id),
    overall_score REAL,
    quality REAL,
    growth REAL,
    balance_sheet REAL,
    valuation REAL,
    partner_leverage REAL,
    trend_exposure REAL,
    evidence_freshness REAL,
    bull_case TEXT,
    bear_case TEXT,
    scored_at TEXT DEFAULT (datetime('now'))
);

CREATE INDEX IF NOT EXISTS idx_scores_company ON scores(company_id);

-- ── Watchlist ───────────────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS watchlist (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    company_id TEXT NOT NULL REFERENCES companies(id) UNIQUE,
    added_at TEXT DEFAULT (datetime('now')),
    notes TEXT
);

-- ── Job Runs ────────────────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS job_runs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    job_name TEXT NOT NULL,
    status TEXT DEFAULT 'running', -- running, success, failed
    started_at TEXT DEFAULT (datetime('now')),
    finished_at TEXT,
    records_processed INTEGER DEFAULT 0,
    error_message TEXT
);

-- ── Price Cache ─────────────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS price_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    company_id TEXT NOT NULL REFERENCES companies(id),
    date TEXT NOT NULL,
    open REAL,
    high REAL,
    low REAL,
    close REAL,
    volume INTEGER,
    source TEXT DEFAULT 'alpha_vantage',
    UNIQUE(company_id, date)
);

CREATE INDEX IF NOT EXISTS idx_prices_company_date ON price_history(company_id, date);

-- ── News Cache ──────────────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS news (
    id TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    summary TEXT,
    url TEXT,
    source TEXT,
    published_at TEXT,
    sentiment_score REAL,
    sentiment_label TEXT,
    created_at TEXT DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS company_news (
    company_id TEXT NOT NULL REFERENCES companies(id),
    news_id TEXT NOT NULL REFERENCES news(id),
    relevance REAL DEFAULT 1.0,
    PRIMARY KEY (company_id, news_id)
);
