# AGENTS.md — Equity Intelligence App

## Architecture

One repo, two runtime processes:
1. **Interactive app** — FastAPI backend + React frontend on localhost
2. **Background pipeline** — Scheduled jobs for discovery, ingestion, graph building, scoring

Both processes share the same SQLite database and provider adapters.

## Tech Stack

- **Backend:** Python 3.11+ / FastAPI / SQLite / httpx
- **Frontend:** React 18+ / TypeScript / Vite / Plotly / react-force-graph-2d
- **Database:** SQLite (canonical store) — vector stores are supplementary only
- **Charts:** Plotly (candlestick, radar, sparklines) + D3/force-graph (partner graph)

## Rules

1. **Never hardcode API keys** — use `.env` and `config.py`
2. **All provider adapters must implement `providers/base.py`** interface
3. **SQLite is the canonical store** — vector stores (FAISS/Chroma) are for retrieval only
4. **Partner graph edges must always preserve** `evidence_doc_id` and `evidence_text`
5. **Investment scores must be transparent** factor-based, never opaque
6. **Prefer official APIs over scraping** — respect robots.txt and rate limits
7. **All ingestion jobs must be idempotent** and log to `job_runs` table
8. **Frontend must handle loading, empty, and error states** for every data fetch
9. **Dark mode is the only theme** — no light mode toggle
10. **Keep UI responsive** — heavy work belongs in the background pipeline, not API routes

## Provider Priority

1. **SEC EDGAR** (free, no key, authoritative for filings)
2. **Alpha Vantage** (free tier, 25 req/day)
3. **Moomoo OpenD** (requires local gateway running)

## File Conventions

- Backend routes: `backend/app/api/routes/{resource}.py`
- Provider adapters: `backend/app/providers/{provider}.py`
- Frontend pages: `frontend/src/pages/{PageName}.tsx`
- Frontend components: `frontend/src/components/{ComponentName}.tsx`
- Database migrations: `backend/app/db/migrations/{NNN}_{description}.sql`

## Sector Categories

Companies should be tagged with sector categories for the partner graph:
- Semiconductors
- Manufacturing / Foundry
- Cloud / SaaS
- Consumer Electronics
- Software / OS
- Automotive / EV
- AI / ML
- Networking / Telecom
- Financial Services
- Healthcare / Biotech
- Energy
- Defense / Aerospace
- Retail / E-commerce

## Scoring Factors

Investment quality scores use these weighted factors:
- Business Quality (0.20)
- Growth Quality (0.15)
- Balance Sheet Resilience (0.15)
- Valuation Context (0.10)
- Partner Leverage (0.15)
- Technology Theme Exposure (0.15)
- Evidence Freshness (0.10)
