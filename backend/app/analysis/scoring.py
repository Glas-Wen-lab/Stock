"""Investment quality scoring with transparent factor weights."""

from dataclasses import dataclass
from typing import Optional


WEIGHTS = {
    "quality": 0.20,
    "growth": 0.15,
    "balance_sheet": 0.15,
    "valuation": 0.10,
    "partner_leverage": 0.15,
    "trend_exposure": 0.15,
    "evidence_freshness": 0.10,
}


@dataclass
class InvestmentScore:
    company_id: str
    overall_score: float
    quality: float
    growth: float
    balance_sheet: float
    valuation: float
    partner_leverage: float
    trend_exposure: float
    evidence_freshness: float
    bull_case: str = ""
    bear_case: str = ""


def score_company(
    quality: float,
    growth: float,
    balance_sheet: float,
    valuation: float,
    partner_leverage: float,
    trend_exposure: float,
    evidence_freshness: float,
) -> float:
    """Calculate weighted overall score from individual factors."""
    return round(
        quality * WEIGHTS["quality"]
        + growth * WEIGHTS["growth"]
        + balance_sheet * WEIGHTS["balance_sheet"]
        + valuation * WEIGHTS["valuation"]
        + partner_leverage * WEIGHTS["partner_leverage"]
        + trend_exposure * WEIGHTS["trend_exposure"]
        + evidence_freshness * WEIGHTS["evidence_freshness"],
        4,
    )
