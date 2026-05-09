"""Alpha Vantage data provider — live market data."""

import httpx
from typing import Optional
from app.providers.base import DataProvider, CompanyProfile, OHLCV, Quote, SearchResult
from app.core.config import settings
from app.core.logging import logger

BASE_URL = "https://www.alphavantage.co/query"


class AlphaVantageProvider(DataProvider):
    """Alpha Vantage API adapter (free tier: 25 req/day, 5 req/min)."""

    def __init__(self):
        self.api_key = settings.alpha_vantage_api_key
        self.client = httpx.AsyncClient(timeout=30.0)

    async def _request(self, **params) -> dict:
        params["apikey"] = self.api_key
        resp = await self.client.get(BASE_URL, params=params)
        resp.raise_for_status()
        data = resp.json()
        if "Error Message" in data or "Note" in data:
            msg = data.get("Error Message") or data.get("Note", "Rate limited")
            logger.warning(f"Alpha Vantage: {msg}")
            return {}
        return data

    async def get_company_profile(self, symbol: str) -> Optional[CompanyProfile]:
        data = await self._request(function="OVERVIEW", symbol=symbol)
        if not data or "Symbol" not in data:
            return None
        return CompanyProfile(
            symbol=data.get("Symbol", symbol),
            name=data.get("Name", ""),
            exchange=data.get("Exchange", ""),
            sector=data.get("Sector", ""),
            industry=data.get("Industry", ""),
            market_cap=float(data.get("MarketCapitalization", 0)),
            description=data.get("Description", ""),
            website=data.get("OfficialSite", ""),
            country=data.get("Country", "US"),
            cik=data.get("CIK", ""),
        )

    async def get_price_history(self, symbol: str, period: str = "6mo") -> list[OHLCV]:
        data = await self._request(function="TIME_SERIES_DAILY", symbol=symbol, outputsize="full" if period == "1y" else "compact")
        ts = data.get("Time Series (Daily)", {})
        results = []
        for date_str, values in sorted(ts.items()):
            results.append(OHLCV(
                date=date_str,
                open=float(values["1. open"]),
                high=float(values["2. high"]),
                low=float(values["3. low"]),
                close=float(values["4. close"]),
                volume=int(values["5. volume"]),
            ))
        return results

    async def get_quote(self, symbol: str) -> Optional[Quote]:
        data = await self._request(function="GLOBAL_QUOTE", symbol=symbol)
        gq = data.get("Global Quote", {})
        if not gq:
            return None
        return Quote(
            symbol=gq.get("01. symbol", symbol),
            price=float(gq.get("05. price", 0)),
            change=float(gq.get("09. change", 0)),
            change_percent=float(gq.get("10. change percent", "0%").replace("%", "")),
            volume=int(gq.get("06. volume", 0)),
            timestamp=gq.get("07. latest trading day", ""),
        )

    async def search_companies(self, query: str) -> list[SearchResult]:
        data = await self._request(function="SYMBOL_SEARCH", keywords=query)
        matches = data.get("bestMatches", [])
        return [SearchResult(
            symbol=m.get("1. symbol", ""),
            name=m.get("2. name", ""),
            type=m.get("3. type", ""),
            region=m.get("4. region", ""),
            match_score=float(m.get("9. matchScore", 0)),
        ) for m in matches]

    async def is_available(self) -> bool:
        try:
            data = await self._request(function="GLOBAL_QUOTE", symbol="AAPL")
            return "Global Quote" in data
        except Exception:
            return False
