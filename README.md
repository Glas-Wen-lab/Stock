# Equity Intelligence — Local-First Research App

A local-first equity intelligence application for public and pre-IPO company research. One user, one machine, full control.

## Features

- **Dashboard** — Watchlist with sparklines, market pulse, quick search
- **Company Detail** — Interactive candlestick charts, key metrics, investment scores
- **Partner Graph** — Force-directed visualization of company relationships by sector
- **Filings & News** — SEC filings browser with document type filtering
- **Investment Scores** — Transparent factor-based quality scorecards
- **Settings** — API key config, watchlist management, data export

## Architecture

```
equity-intel/
├── backend/     # Python FastAPI + SQLite
├── frontend/    # React + TypeScript + Vite
├── data/        # SQLite database (gitignored)
└── AGENTS.md    # AI agent instructions
```

Two runtime processes:
1. **Interactive app** — FastAPI REST API + React UI on localhost
2. **Background pipeline** — Scheduled jobs for data ingestion and analysis

## Quick Start

```bash
# 1. Copy environment template
cp .env.example .env
# Edit .env with your API keys

# 2. Install dependencies and start
make setup
make dev
```

Backend: http://localhost:8000
Frontend: http://localhost:5173
API docs: http://localhost:8000/docs

## API Keys Required

| Key | Source | Cost |
|-----|--------|------|
| `ALPHA_VANTAGE_API_KEY` | [alphavantage.co](https://www.alphavantage.co/support/#api-key) | Free |
| `SEC_EDGAR_USER_AGENT` | Your name + email | Free |
| `MOOMOO_HOST/PORT` | [Moomoo OpenD](https://www.moomoo.com) | Free w/ account |

## Development

```bash
make backend    # Start backend only
make frontend   # Start frontend only
make dev        # Start both
make db-init    # Initialize/reset database
make test       # Run all tests
make lint       # Lint code
```

## Data Sources

1. **SEC EDGAR** — Company filings, XBRL data, registration statements
2. **Alpha Vantage** — Stock quotes, price history, company overview
3. **Moomoo OpenD** — Real-time quotes, HK/US market data (requires local gateway)

## License

Private — personal use only.
