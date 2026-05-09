# Security Policy — Equity Intelligence App

## Secrets Handling

- All API keys and credentials are stored in `.env` (gitignored)
- Never commit `.env` to version control
- Use `.env.example` as a template
- Backend reads secrets via `pydantic-settings` from environment variables

## Data Privacy

- All data stays on localhost — no cloud storage or telemetry
- SQLite database stored in `data/` directory
- No user analytics or tracking
- Model outputs (scores, memos) are advisory, not trading instructions

## Logging

- Logs do NOT contain API keys, account IDs, or sensitive prompts
- Log level configurable via `LOG_LEVEL` environment variable
- Log files stored locally only

## Backups

- Backup `data/equity_intel.db` regularly
- Vector index files (if used) should be backed up alongside SQLite
- Configuration in `.env` should be backed up separately and securely

## Rate Limits

- Alpha Vantage: 5 req/min, 25 req/day (free tier)
- SEC EDGAR: 10 req/sec (fair access policy)
- Moomoo OpenD: provider-specific quotas based on account level
- All adapters implement backoff and retry logic

## Scraping Policy

- Prefer official APIs for all data
- If crawling is necessary, respect `robots.txt` and Terms of Service
- Rate-limit all HTTP requests
- Cache aggressively to minimize external calls
