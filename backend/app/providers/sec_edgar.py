"""SEC EDGAR data provider — free, no API key required."""

import httpx
from typing import Optional
from app.providers.base import DataProvider, CompanyProfile, OHLCV, Quote, SearchResult
from app.core.config import settings
from app.core.logging import logger

BASE_URL = "https://data.sec.gov"
EFTS_URL = "https://efts.sec.gov/LATEST"


class SECEdgarProvider(DataProvider):
    """SEC EDGAR API adapter. Free, rate limit 10 req/sec."""

    def __init__(self):
        self.headers = {
            "User-Agent": settings.sec_edgar_user_agent,
            "Accept": "application/json",
        }
        self.client = httpx.AsyncClient(timeout=30.0, headers=self.headers)

    async def get_company_profile(self, symbol: str) -> Optional[CompanyProfile]:
        return None  # EDGAR is for filings, not profiles

    async def get_price_history(self, symbol: str, period: str = "6mo") -> list[OHLCV]:
        return []  # EDGAR doesn't provide price data

    async def get_quote(self, symbol: str) -> Optional[Quote]:
        return None  # EDGAR doesn't provide quotes

    async def search_companies(self, query: str) -> list[SearchResult]:
        """Search EDGAR company database."""
        try:
            resp = await self.client.get(f"{EFTS_URL}/search-index?q={query}&dateRange=custom&startdt=2020-01-01&enddt=2030-01-01")
            resp.raise_for_status()
            data = resp.json()
            hits = data.get("hits", {}).get("hits", [])
            return [SearchResult(
                symbol=h.get("_source", {}).get("tickers", ""),
                name=h.get("_source", {}).get("entity_name", ""),
                type="SEC Filing",
                region="US",
            ) for h in hits[:20]]
        except Exception as e:
            logger.warning(f"EDGAR search failed: {e}")
            return []

    async def get_filings(self, cik: str, filing_type: str = "") -> list[dict]:
        """Get company filings from EDGAR."""
        cik_padded = cik.lstrip("0").zfill(10)
        try:
            resp = await self.client.get(f"{BASE_URL}/submissions/CIK{cik_padded}.json")
            resp.raise_for_status()
            data = resp.json()
            recent = data.get("filings", {}).get("recent", {})
            forms = recent.get("form", [])
            dates = recent.get("filingDate", [])
            accessions = recent.get("accessionNumber", [])
            docs = recent.get("primaryDocument", [])
            descs = recent.get("primaryDocDescription", [])
            filings = []
            for i in range(len(forms)):
                if filing_type and forms[i] != filing_type:
                    continue
                acc_clean = accessions[i].replace("-", "")
                filings.append({
                    "form": forms[i],
                    "filing_date": dates[i],
                    "accession": accessions[i],
                    "document": docs[i] if i < len(docs) else "",
                    "description": descs[i] if i < len(descs) else "",
                    "url": f"https://www.sec.gov/Archives/edgar/data/{cik_padded}/{acc_clean}/{docs[i]}" if i < len(docs) else "",
                })
            return filings[:50]
        except Exception as e:
            logger.warning(f"EDGAR filings fetch failed for CIK {cik}: {e}")
            return []

    async def get_company_facts(self, cik: str) -> dict:
        """Get XBRL company facts from EDGAR."""
        cik_padded = cik.lstrip("0").zfill(10)
        try:
            resp = await self.client.get(f"{BASE_URL}/api/xbrl/companyfacts/CIK{cik_padded}.json")
            resp.raise_for_status()
            return resp.json()
        except Exception as e:
            logger.warning(f"EDGAR facts fetch failed: {e}")
            return {}

    async def is_available(self) -> bool:
        try:
            resp = await self.client.get(f"{BASE_URL}/submissions/CIK0000320193.json")
            return resp.status_code == 200
        except Exception:
            return False
