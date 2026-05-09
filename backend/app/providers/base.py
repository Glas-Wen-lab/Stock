"""Abstract base class for data providers."""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Optional


@dataclass
class CompanyProfile:
    symbol: str
    name: str
    exchange: str
    sector: str
    industry: str
    market_cap: float
    description: str
    website: str
    country: str = "US"
    cik: str = ""


@dataclass
class OHLCV:
    date: str
    open: float
    high: float
    low: float
    close: float
    volume: int


@dataclass
class Quote:
    symbol: str
    price: float
    change: float
    change_percent: float
    volume: int
    timestamp: str


@dataclass
class SearchResult:
    symbol: str
    name: str
    type: str
    region: str
    match_score: float = 1.0


class DataProvider(ABC):
    """Abstract interface for market data providers."""

    @abstractmethod
    async def get_company_profile(self, symbol: str) -> Optional[CompanyProfile]:
        ...

    @abstractmethod
    async def get_price_history(self, symbol: str, period: str = "6mo") -> list[OHLCV]:
        ...

    @abstractmethod
    async def get_quote(self, symbol: str) -> Optional[Quote]:
        ...

    @abstractmethod
    async def search_companies(self, query: str) -> list[SearchResult]:
        ...

    @abstractmethod
    async def is_available(self) -> bool:
        ...
