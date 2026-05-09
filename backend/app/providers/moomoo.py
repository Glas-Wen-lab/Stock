"""Moomoo OpenD provider — connects to local OpenD gateway for real-time market data.

Requirements:
  - Moomoo OpenD running locally (download from moomoo.com)
  - Logged in with your Moomoo account
  - Default: 127.0.0.1:11111

Symbol format: "US.AAPL", "HK.00700", etc.
"""

import asyncio
from typing import Optional
from datetime import datetime, timedelta
from app.providers.base import DataProvider, CompanyProfile, OHLCV, Quote, SearchResult
from app.core.config import settings
from app.core.logging import logger

# Moomoo SDK uses synchronous calls, we wrap them in asyncio
try:
    from moomoo import (
        OpenQuoteContext,
        SubType,
        KLType,
        KL_FIELD,
        RET_OK,
        Market,
        SecurityType,
        SortField,
        FinancialQuarter,
    )
    MOOMOO_AVAILABLE = True
except ImportError:
    MOOMOO_AVAILABLE = False
    logger.info("moomoo-api not installed — Moomoo adapter disabled")


# Market prefix mapping
MARKET_PREFIXES = {
    "NASDAQ": "US",
    "NYSE": "US",
    "AMEX": "US",
    "HKSE": "HK",
    "SEHK": "HK",
    "SSE": "SH",
    "SZSE": "SZ",
}


def _to_moomoo_symbol(ticker: str, exchange: str = "NASDAQ") -> str:
    """Convert our ticker format to Moomoo format (e.g. 'AAPL' -> 'US.AAPL')."""
    prefix = MARKET_PREFIXES.get(exchange, "US")
    if "." in ticker and ticker.split(".")[0] in ("US", "HK", "SH", "SZ"):
        return ticker  # Already in Moomoo format
    return f"{prefix}.{ticker}"


def _from_moomoo_symbol(moomoo_code: str) -> tuple[str, str]:
    """Convert Moomoo format to (ticker, market). E.g. 'US.AAPL' -> ('AAPL', 'US')."""
    parts = moomoo_code.split(".", 1)
    if len(parts) == 2:
        return parts[1], parts[0]
    return moomoo_code, "US"


class MoomooProvider(DataProvider):
    """Moomoo OpenD adapter for real-time and historical market data.

    Connects to the local OpenD gateway. OpenD must be running and logged in.
    """

    def __init__(self):
        self.host = settings.moomoo_host
        self.port = settings.moomoo_port
        self._available: Optional[bool] = None

    def _get_quote_ctx(self) -> 'OpenQuoteContext':
        """Create a new quote context (synchronous)."""
        return OpenQuoteContext(host=self.host, port=self.port)

    async def _run_sync(self, func, *args, **kwargs):
        """Run a synchronous moomoo SDK call in a thread executor."""
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, lambda: func(*args, **kwargs))

    async def is_available(self) -> bool:
        """Check if OpenD gateway is reachable via fast TCP probe."""
        if not MOOMOO_AVAILABLE:
            self._available = False
            return False

        # Fast TCP socket check (2s timeout) — avoids SDK's infinite retry loop
        import socket
        def _tcp_check():
            try:
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                sock.settimeout(2.0)
                result = sock.connect_ex((self.host, self.port))
                sock.close()
                return result == 0
            except Exception:
                return False

        try:
            reachable = await self._run_sync(_tcp_check)
            if not reachable:
                self._available = False
                logger.info(f"Moomoo OpenD not reachable at {self.host}:{self.port}")
                return False

            # TCP port is open — now verify with SDK
            def _sdk_check():
                ctx = self._get_quote_ctx()
                ret, data = ctx.get_global_state()
                ctx.close()
                return ret == RET_OK

            self._available = await asyncio.wait_for(
                self._run_sync(_sdk_check), timeout=5.0
            )
            if self._available:
                logger.info(f"Moomoo OpenD connected at {self.host}:{self.port}")
            return self._available
        except (asyncio.TimeoutError, Exception) as e:
            logger.info(f"Moomoo OpenD not available: {e}")
            self._available = False
            return False

    async def get_company_profile(self, symbol: str) -> Optional[CompanyProfile]:
        """Get company profile/snapshot from Moomoo."""
        if not MOOMOO_AVAILABLE:
            return None

        moomoo_code = _to_moomoo_symbol(symbol)

        def _fetch():
            ctx = self._get_quote_ctx()
            try:
                ret, data = ctx.get_market_snapshot([moomoo_code])
                if ret != RET_OK or data is None or data.empty:
                    return None
                row = data.iloc[0]
                return CompanyProfile(
                    symbol=symbol,
                    name=str(row.get("name", symbol)),
                    exchange=str(row.get("exchange", "")),
                    sector=str(row.get("plate_name", "")),
                    industry=str(row.get("plate_name", "")),
                    market_cap=float(row.get("market_val", 0)),
                    description="",
                    website="",
                    country="US" if moomoo_code.startswith("US.") else "HK",
                )
            finally:
                ctx.close()

        try:
            return await self._run_sync(_fetch)
        except Exception as e:
            logger.warning(f"Moomoo get_company_profile failed for {symbol}: {e}")
            return None

    async def get_price_history(self, symbol: str, period: str = "6mo") -> list[OHLCV]:
        """Get historical candlestick data from Moomoo."""
        if not MOOMOO_AVAILABLE:
            return []

        moomoo_code = _to_moomoo_symbol(symbol)

        # Determine date range
        end_date = datetime.now().strftime("%Y-%m-%d")
        days_map = {"1mo": 30, "3mo": 90, "6mo": 180, "1y": 365, "2y": 730}
        days = days_map.get(period, 180)
        start_date = (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%d")

        def _fetch():
            ctx = self._get_quote_ctx()
            try:
                ret, data, _ = ctx.request_history_kline(
                    moomoo_code,
                    start=start_date,
                    end=end_date,
                    ktype=KLType.K_DAY,
                    max_count=500,
                )
                if ret != RET_OK or data is None or data.empty:
                    return []

                results = []
                for _, row in data.iterrows():
                    results.append(OHLCV(
                        date=str(row.get("time_key", ""))[:10],
                        open=float(row.get("open", 0)),
                        high=float(row.get("high", 0)),
                        low=float(row.get("low", 0)),
                        close=float(row.get("close", 0)),
                        volume=int(row.get("volume", 0)),
                    ))
                return results
            finally:
                ctx.close()

        try:
            return await self._run_sync(_fetch)
        except Exception as e:
            logger.warning(f"Moomoo get_price_history failed for {symbol}: {e}")
            return []

    async def get_quote(self, symbol: str) -> Optional[Quote]:
        """Get real-time or snapshot quote from Moomoo."""
        if not MOOMOO_AVAILABLE:
            return None

        moomoo_code = _to_moomoo_symbol(symbol)

        def _fetch():
            ctx = self._get_quote_ctx()
            try:
                ret, data = ctx.get_market_snapshot([moomoo_code])
                if ret != RET_OK or data is None or data.empty:
                    return None
                row = data.iloc[0]
                last_price = float(row.get("last_price", 0))
                prev_close = float(row.get("prev_close_price", last_price))
                change = last_price - prev_close
                change_pct = (change / prev_close * 100) if prev_close else 0

                return Quote(
                    symbol=symbol,
                    price=last_price,
                    change=round(change, 4),
                    change_percent=round(change_pct, 2),
                    volume=int(row.get("volume", 0)),
                    timestamp=str(row.get("update_time", "")),
                )
            finally:
                ctx.close()

        try:
            return await self._run_sync(_fetch)
        except Exception as e:
            logger.warning(f"Moomoo get_quote failed for {symbol}: {e}")
            return None

    async def search_companies(self, query: str) -> list[SearchResult]:
        """Search for companies via Moomoo."""
        if not MOOMOO_AVAILABLE:
            return []

        def _fetch():
            ctx = self._get_quote_ctx()
            try:
                ret, data = ctx.get_stock_filter(
                    market=Market.US,
                    filter_list=[],
                )
                # Moomoo's stock filter doesn't do text search well,
                # so we use a simpler approach
                ctx.close()
                return []
            except Exception:
                ctx.close()
                return []

        # Moomoo doesn't have a great text search API — return empty
        # and let the local DB + Alpha Vantage handle search
        return []

    async def get_realtime_quotes(self, symbols: list[str]) -> list[Quote]:
        """Get batch real-time quotes for multiple symbols."""
        if not MOOMOO_AVAILABLE:
            return []

        moomoo_codes = [_to_moomoo_symbol(s) for s in symbols]

        def _fetch():
            ctx = self._get_quote_ctx()
            try:
                ret, data = ctx.get_market_snapshot(moomoo_codes)
                if ret != RET_OK or data is None or data.empty:
                    return []

                results = []
                for _, row in data.iterrows():
                    ticker, market = _from_moomoo_symbol(str(row.get("code", "")))
                    last_price = float(row.get("last_price", 0))
                    prev_close = float(row.get("prev_close_price", last_price))
                    change = last_price - prev_close
                    change_pct = (change / prev_close * 100) if prev_close else 0

                    results.append(Quote(
                        symbol=ticker,
                        price=last_price,
                        change=round(change, 4),
                        change_percent=round(change_pct, 2),
                        volume=int(row.get("volume", 0)),
                        timestamp=str(row.get("update_time", "")),
                    ))
                return results
            finally:
                ctx.close()

        try:
            return await self._run_sync(_fetch)
        except Exception as e:
            logger.warning(f"Moomoo batch quotes failed: {e}")
            return []
