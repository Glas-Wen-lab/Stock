"""API routes for companies, prices, filings, news, partners, scores, watchlist, and health."""

from fastapi import APIRouter, HTTPException, Query
from app.db.session import query_db, execute_db
from app.providers.sec_edgar import SECEdgarProvider
from app.providers.alpha_vantage import AlphaVantageProvider
from app.providers.moomoo import MoomooProvider
from app.core.logging import logger
from dataclasses import asdict

health_router = APIRouter(tags=["health"])
companies_router = APIRouter(prefix="/api/companies", tags=["companies"])
prices_router = APIRouter(prefix="/api/prices", tags=["prices"])
filings_router = APIRouter(prefix="/api/filings", tags=["filings"])
news_router = APIRouter(prefix="/api/news", tags=["news"])
partners_router = APIRouter(prefix="/api/partners", tags=["partners"])
scores_router = APIRouter(prefix="/api/scores", tags=["scores"])
watchlist_router = APIRouter(prefix="/api/watchlist", tags=["watchlist"])
search_router = APIRouter(prefix="/api/search", tags=["search"])
themes_router = APIRouter(prefix="/api/themes", tags=["themes"])

edgar = SECEdgarProvider()
av = AlphaVantageProvider()
moomoo = MoomooProvider()


# ── Health ───────────────────────────────────────────────────────────

@health_router.get("/health")
async def health():
    return {"status": "ok", "version": "0.1.0", "app": "Equity Intelligence"}


@health_router.get("/health/providers")
async def provider_status():
    """Check which data providers are available."""
    moomoo_ok = await moomoo.is_available()
    return {
        "moomoo": {"available": moomoo_ok, "host": moomoo.host, "port": moomoo.port},
        "alpha_vantage": {"available": True, "note": "25 req/day free tier"},
        "sec_edgar": {"available": True, "note": "No key required"},
    }


# ── Companies ────────────────────────────────────────────────────────

@companies_router.get("")
async def list_companies(sector: str = None, limit: int = 50):
    if sector:
        return query_db("SELECT * FROM companies WHERE sector = ? LIMIT ?", (sector, limit))
    return query_db("SELECT * FROM companies LIMIT ?", (limit,))


@companies_router.get("/{company_id}")
async def get_company(company_id: str):
    company = query_db("SELECT * FROM companies WHERE id = ?", (company_id,), one=True)
    if not company:
        raise HTTPException(status_code=404, detail="Company not found")
    themes = query_db(
        "SELECT t.*, ct.relevance FROM themes t JOIN company_themes ct ON t.id = ct.theme_id WHERE ct.company_id = ?",
        (company_id,)
    )
    company["themes"] = themes
    return company


# ── Prices ───────────────────────────────────────────────────────────

@prices_router.get("/{company_id}")
async def get_prices(company_id: str, days: int = 180):
    prices = query_db(
        "SELECT date, open, high, low, close, volume FROM price_history WHERE company_id = ? ORDER BY date DESC LIMIT ?",
        (company_id, days)
    )
    return list(reversed(prices))


@prices_router.get("/{company_id}/quote")
async def get_quote(company_id: str):
    company = query_db("SELECT ticker, exchange FROM companies WHERE id = ?", (company_id,), one=True)
    if not company:
        raise HTTPException(status_code=404)
    # Try Moomoo first (real-time), then Alpha Vantage, then cached
    try:
        if await moomoo.is_available():
            quote = await moomoo.get_quote(company["ticker"])
            if quote:
                logger.info(f"Quote for {company['ticker']} from Moomoo")
                return {**asdict(quote), "source": "moomoo"}
    except Exception as e:
        logger.warning(f"Moomoo quote failed for {company['ticker']}: {e}")
    try:
        quote = await av.get_quote(company["ticker"])
        if quote:
            return {**asdict(quote), "source": "alpha_vantage"}
    except Exception:
        pass
    # Fallback to latest cached price
    latest = query_db(
        "SELECT date, close as price FROM price_history WHERE company_id = ? ORDER BY date DESC LIMIT 1",
        (company_id,), one=True
    )
    return {**(latest or {}), "price": (latest or {}).get("price", 0), "symbol": company["ticker"], "source": "cache"}


@prices_router.get("/{company_id}/sparkline")
async def get_sparkline(company_id: str):
    prices = query_db(
        "SELECT close FROM price_history WHERE company_id = ? ORDER BY date DESC LIMIT 30",
        (company_id,)
    )
    return [p["close"] for p in reversed(prices)]


# ── Filings ──────────────────────────────────────────────────────────

@filings_router.get("/{company_id}")
async def get_filings(company_id: str, doc_type: str = None):
    company = query_db("SELECT cik FROM companies WHERE id = ?", (company_id,), one=True)
    if not company or not company.get("cik"):
        # Return from local DB
        if doc_type:
            return query_db("SELECT * FROM documents WHERE company_id = ? AND doc_type = ? ORDER BY filed_date DESC", (company_id, doc_type))
        return query_db("SELECT * FROM documents WHERE company_id = ? ORDER BY filed_date DESC LIMIT 30", (company_id,))
    try:
        filings = await edgar.get_filings(company["cik"], doc_type or "")
        return filings[:30]
    except Exception:
        return query_db("SELECT * FROM documents WHERE company_id = ? ORDER BY filed_date DESC LIMIT 30", (company_id,))


# ── News ─────────────────────────────────────────────────────────────

@news_router.get("")
async def list_news(limit: int = 20):
    return query_db("SELECT * FROM news ORDER BY published_at DESC LIMIT ?", (limit,))


@news_router.get("/{company_id}")
async def get_company_news(company_id: str):
    return query_db(
        "SELECT n.* FROM news n JOIN company_news cn ON n.id = cn.news_id WHERE cn.company_id = ? ORDER BY n.published_at DESC",
        (company_id,)
    )


# ── Partners ─────────────────────────────────────────────────────────

@partners_router.get("/{company_id}")
async def get_partners(company_id: str):
    outgoing = query_db(
        """SELECT r.*, c.name as partner_name, c.ticker as partner_ticker, c.sector as partner_sector
           FROM relationships r JOIN companies c ON r.dst_company_id = c.id
           WHERE r.src_company_id = ? ORDER BY r.confidence DESC""",
        (company_id,)
    )
    incoming = query_db(
        """SELECT r.*, c.name as partner_name, c.ticker as partner_ticker, c.sector as partner_sector
           FROM relationships r JOIN companies c ON r.src_company_id = c.id
           WHERE r.dst_company_id = ? ORDER BY r.confidence DESC""",
        (company_id,)
    )
    return {"outgoing": outgoing, "incoming": incoming}


@partners_router.get("")
async def get_full_graph():
    """Get the full partner graph for visualization."""
    companies = query_db("SELECT id, name, ticker, sector, market_cap FROM companies")
    relationships = query_db(
        "SELECT src_company_id, dst_company_id, relation_type, confidence, evidence_text FROM relationships"
    )
    return {"nodes": companies, "edges": relationships}


# ── Scores ───────────────────────────────────────────────────────────

@scores_router.get("/{company_id}")
async def get_scores(company_id: str):
    score = query_db(
        "SELECT * FROM scores WHERE company_id = ? ORDER BY scored_at DESC LIMIT 1",
        (company_id,), one=True
    )
    if not score:
        raise HTTPException(status_code=404, detail="No scores found")
    return score


@scores_router.get("")
async def list_scores():
    return query_db(
        """SELECT s.*, c.name, c.ticker, c.sector FROM scores s
           JOIN companies c ON s.company_id = c.id
           ORDER BY s.overall_score DESC"""
    )


# ── Watchlist ────────────────────────────────────────────────────────

@watchlist_router.get("")
async def get_watchlist():
    return query_db(
        """SELECT w.*, c.name, c.ticker, c.sector, c.market_cap, c.exchange
           FROM watchlist w JOIN companies c ON w.company_id = c.id
           ORDER BY w.added_at DESC"""
    )


@watchlist_router.post("/{company_id}")
async def add_to_watchlist(company_id: str):
    company = query_db("SELECT id FROM companies WHERE id = ?", (company_id,), one=True)
    if not company:
        raise HTTPException(status_code=404, detail="Company not found")
    try:
        execute_db("INSERT INTO watchlist (company_id) VALUES (?)", (company_id,))
    except Exception:
        pass  # Already in watchlist
    return {"status": "added", "company_id": company_id}


@watchlist_router.delete("/{company_id}")
async def remove_from_watchlist(company_id: str):
    execute_db("DELETE FROM watchlist WHERE company_id = ?", (company_id,))
    return {"status": "removed", "company_id": company_id}


# ── Search ───────────────────────────────────────────────────────────

@search_router.get("")
async def search(q: str = Query(..., min_length=1)):
    local = query_db(
        "SELECT id, name, ticker, sector, exchange FROM companies WHERE name LIKE ? OR ticker LIKE ? LIMIT 10",
        (f"%{q}%", f"%{q}%")
    )
    return {"results": local}


# ── Themes ───────────────────────────────────────────────────────────

@themes_router.get("")
async def list_themes():
    return query_db("SELECT * FROM themes")
