"""Seed database with demo companies, relationships, scores, and watchlist."""

import uuid
import json
from datetime import datetime, timedelta
import random
from app.db.session import get_connection, init_db
from app.core.logging import logger

COMPANIES = [
    {"id": "AAPL", "name": "Apple Inc.", "ticker": "AAPL", "exchange": "NASDAQ", "cik": "0000320193", "sector": "Consumer Electronics", "industry": "Consumer Electronics", "market_cap": 3200000000000, "description": "Designs, manufactures, and markets smartphones, personal computers, tablets, wearables, and accessories.", "website": "https://apple.com"},
    {"id": "MSFT", "name": "Microsoft Corporation", "ticker": "MSFT", "exchange": "NASDAQ", "cik": "0000789019", "sector": "Software / OS", "industry": "Software—Infrastructure", "market_cap": 3100000000000, "description": "Develops and licenses software, services, devices, and solutions worldwide.", "website": "https://microsoft.com"},
    {"id": "NVDA", "name": "NVIDIA Corporation", "ticker": "NVDA", "exchange": "NASDAQ", "cik": "0001045810", "sector": "Semiconductors", "industry": "Semiconductors", "market_cap": 2800000000000, "description": "Provides graphics and compute solutions for gaming, data center, and automotive markets.", "website": "https://nvidia.com"},
    {"id": "GOOGL", "name": "Alphabet Inc.", "ticker": "GOOGL", "exchange": "NASDAQ", "cik": "0001652044", "sector": "Cloud / SaaS", "industry": "Internet Content & Information", "market_cap": 2100000000000, "description": "Operates Google Search, YouTube, Cloud, and various technology businesses.", "website": "https://abc.xyz"},
    {"id": "AMZN", "name": "Amazon.com Inc.", "ticker": "AMZN", "exchange": "NASDAQ", "cik": "0001018724", "sector": "Cloud / SaaS", "industry": "Internet Retail", "market_cap": 1900000000000, "description": "Engages in retail, cloud computing (AWS), digital streaming, and AI.", "website": "https://amazon.com"},
    {"id": "META", "name": "Meta Platforms Inc.", "ticker": "META", "exchange": "NASDAQ", "cik": "0001326801", "sector": "Software / OS", "industry": "Internet Content & Information", "market_cap": 1300000000000, "description": "Builds technologies for social connection through Facebook, Instagram, WhatsApp, and Reality Labs.", "website": "https://meta.com"},
    {"id": "TSLA", "name": "Tesla Inc.", "ticker": "TSLA", "exchange": "NASDAQ", "cik": "0001318605", "sector": "Automotive / EV", "industry": "Auto Manufacturers", "market_cap": 800000000000, "description": "Designs, develops, manufactures, and sells electric vehicles and energy solutions.", "website": "https://tesla.com"},
    {"id": "TSM", "name": "Taiwan Semiconductor Manufacturing", "ticker": "TSM", "exchange": "NYSE", "cik": "0001046179", "sector": "Semiconductors", "industry": "Semiconductor Manufacturing", "market_cap": 750000000000, "description": "World's largest dedicated independent semiconductor foundry.", "website": "https://tsmc.com"},
    {"id": "AVGO", "name": "Broadcom Inc.", "ticker": "AVGO", "exchange": "NASDAQ", "cik": "0001649338", "sector": "Semiconductors", "industry": "Semiconductors", "market_cap": 680000000000, "description": "Designs, develops, and supplies semiconductor and infrastructure software solutions.", "website": "https://broadcom.com"},
    {"id": "AMD", "name": "Advanced Micro Devices", "ticker": "AMD", "exchange": "NASDAQ", "cik": "0000002488", "sector": "Semiconductors", "industry": "Semiconductors", "market_cap": 220000000000, "description": "Operates as a semiconductor company providing processors and graphics technologies.", "website": "https://amd.com"},
    {"id": "CRM", "name": "Salesforce Inc.", "ticker": "CRM", "exchange": "NYSE", "cik": "0001108524", "sector": "Cloud / SaaS", "industry": "Software—Application", "market_cap": 250000000000, "description": "Provides customer relationship management technology and enterprise cloud solutions.", "website": "https://salesforce.com"},
    {"id": "INTC", "name": "Intel Corporation", "ticker": "INTC", "exchange": "NASDAQ", "cik": "0000050863", "sector": "Semiconductors", "industry": "Semiconductors", "market_cap": 110000000000, "description": "Designs, manufactures, and sells computing and related products worldwide.", "website": "https://intel.com"},
    {"id": "ORCL", "name": "Oracle Corporation", "ticker": "ORCL", "exchange": "NYSE", "cik": "0001341439", "sector": "Cloud / SaaS", "industry": "Software—Infrastructure", "market_cap": 380000000000, "description": "Offers cloud, license, and hardware products and services.", "website": "https://oracle.com"},
    {"id": "ASML", "name": "ASML Holding NV", "ticker": "ASML", "exchange": "NASDAQ", "cik": "0000937966", "sector": "Semiconductors", "industry": "Semiconductor Equipment", "market_cap": 350000000000, "description": "Develops, produces, and markets advanced semiconductor lithography equipment.", "website": "https://asml.com"},
    {"id": "QCOM", "name": "Qualcomm Inc.", "ticker": "QCOM", "exchange": "NASDAQ", "cik": "0000804328", "sector": "Semiconductors", "industry": "Semiconductors", "market_cap": 190000000000, "description": "Develops and commercializes technologies for mobile, automotive, and IoT.", "website": "https://qualcomm.com"},
]

RELATIONSHIPS = [
    ("AAPL", "TSM", "supplier", 0.95, "TSMC manufactures Apple's A-series and M-series chips under exclusive foundry agreements."),
    ("AAPL", "QCOM", "supplier", 0.85, "Qualcomm supplies 5G modem chips for iPhone lineup."),
    ("NVDA", "TSM", "supplier", 0.95, "TSMC is the sole foundry for NVIDIA's GPU and data center accelerators."),
    ("AMD", "TSM", "supplier", 0.92, "TSMC manufactures AMD's Ryzen and EPYC processors on leading-edge nodes."),
    ("MSFT", "NVDA", "customer", 0.90, "Microsoft Azure is one of NVIDIA's largest data center GPU customers for AI workloads."),
    ("GOOGL", "NVDA", "customer", 0.85, "Google Cloud uses NVIDIA GPUs extensively for AI/ML training infrastructure."),
    ("AMZN", "NVDA", "customer", 0.85, "AWS deploys NVIDIA GPUs across its cloud instances for AI workloads."),
    ("META", "NVDA", "customer", 0.88, "Meta is one of the largest buyers of NVIDIA H100/B200 GPUs for AI training."),
    ("MSFT", "AAPL", "platform", 0.70, "Microsoft Office and Teams are major applications on Apple's platforms."),
    ("TSM", "ASML", "dependency", 0.95, "TSMC relies on ASML's EUV lithography machines for advanced node manufacturing."),
    ("INTC", "ASML", "dependency", 0.90, "Intel depends on ASML EUV equipment for its foundry services roadmap."),
    ("TSLA", "NVDA", "supplier", 0.65, "Tesla uses NVIDIA's Drive platform for autonomous driving development."),
    ("AVGO", "AAPL", "supplier", 0.80, "Broadcom supplies wireless and connectivity chips to Apple."),
    ("CRM", "AMZN", "platform", 0.75, "Salesforce runs significant infrastructure on AWS."),
    ("CRM", "GOOGL", "platform", 0.60, "Salesforce integrates with Google Workspace and uses GCP for some workloads."),
    ("ORCL", "NVDA", "customer", 0.70, "Oracle Cloud Infrastructure deploys NVIDIA GPU clusters for AI."),
    ("AMD", "NVDA", "competitor", 0.85, "AMD competes directly with NVIDIA in data center GPU and AI accelerator markets."),
    ("INTC", "AMD", "competitor", 0.90, "Intel and AMD compete in x86 CPU markets for desktop, laptop, and server."),
    ("MSFT", "GOOGL", "competitor", 0.80, "Microsoft and Google compete in cloud, search, AI, and productivity software."),
    ("AMZN", "MSFT", "competitor", 0.80, "AWS and Azure are the two largest cloud computing platforms."),
    ("QCOM", "AAPL", "competitor", 0.55, "Apple is developing its own modem chips to reduce Qualcomm dependency."),
]

THEMES = [
    {"id": "ai", "name": "AI / Machine Learning", "description": "Artificial intelligence and machine learning technologies", "color": "#8B5CF6"},
    {"id": "semis", "name": "Semiconductors", "description": "Chip design, manufacturing, and equipment", "color": "#06B6D4"},
    {"id": "cloud", "name": "Cloud Computing", "description": "Cloud infrastructure and SaaS platforms", "color": "#3B82F6"},
    {"id": "ev", "name": "Electric Vehicles", "description": "Electric vehicle manufacturers and supply chain", "color": "#10B981"},
    {"id": "consumer", "name": "Consumer Tech", "description": "Consumer electronics and devices", "color": "#F59E0B"},
    {"id": "enterprise", "name": "Enterprise Software", "description": "Enterprise and B2B software solutions", "color": "#EC4899"},
]

COMPANY_THEMES = [
    ("NVDA", "ai", 0.95), ("NVDA", "semis", 0.95),
    ("TSM", "semis", 0.99), ("AMD", "semis", 0.90), ("AMD", "ai", 0.75),
    ("INTC", "semis", 0.85), ("AVGO", "semis", 0.85),
    ("ASML", "semis", 0.95), ("QCOM", "semis", 0.80),
    ("MSFT", "ai", 0.90), ("MSFT", "cloud", 0.95), ("MSFT", "enterprise", 0.85),
    ("GOOGL", "ai", 0.90), ("GOOGL", "cloud", 0.90),
    ("AMZN", "cloud", 0.95), ("AMZN", "ai", 0.70),
    ("META", "ai", 0.85), ("AAPL", "consumer", 0.95),
    ("CRM", "cloud", 0.85), ("CRM", "enterprise", 0.90),
    ("ORCL", "cloud", 0.80), ("ORCL", "enterprise", 0.85),
    ("TSLA", "ev", 0.95), ("TSLA", "ai", 0.60),
]


def _gen_scores():
    scores = []
    for c in COMPANIES:
        q = round(random.uniform(0.5, 0.95), 2)
        g = round(random.uniform(0.3, 0.95), 2)
        bs = round(random.uniform(0.4, 0.95), 2)
        v = round(random.uniform(0.2, 0.8), 2)
        pl = round(random.uniform(0.3, 0.9), 2)
        te = round(random.uniform(0.4, 0.95), 2)
        ef = round(random.uniform(0.5, 1.0), 2)
        overall = round(q*0.20 + g*0.15 + bs*0.15 + v*0.10 + pl*0.15 + te*0.15 + ef*0.10, 2)
        scores.append((c["id"], overall, q, g, bs, v, pl, te, ef,
                        f"Strong market position in {c['sector']} with robust execution.",
                        f"Valuation may be stretched relative to near-term growth."))
    return scores


def _gen_price_history(company_id: str, base_price: float, days: int = 180):
    rows = []
    price = base_price
    today = datetime.now()
    for i in range(days, 0, -1):
        date = (today - timedelta(days=i)).strftime("%Y-%m-%d")
        change = random.gauss(0.0005, 0.02)
        price = max(price * (1 + change), 1.0)
        o = round(price, 2)
        h = round(o * (1 + random.uniform(0, 0.03)), 2)
        l = round(o * (1 - random.uniform(0, 0.03)), 2)
        c = round(random.uniform(l, h), 2)
        vol = random.randint(10_000_000, 200_000_000)
        rows.append((company_id, date, o, h, l, c, vol, "mock"))
    return rows


BASE_PRICES = {"AAPL": 195, "MSFT": 420, "NVDA": 130, "GOOGL": 175, "AMZN": 185,
               "META": 500, "TSLA": 250, "TSM": 170, "AVGO": 170, "AMD": 160,
               "CRM": 280, "INTC": 30, "ORCL": 155, "ASML": 950, "QCOM": 170}


def seed_all():
    """Seed the database with all demo data."""
    init_db()
    conn = get_connection()
    try:
        # Companies
        conn.executemany(
            "INSERT OR REPLACE INTO companies (id,name,ticker,exchange,cik,sector,industry,market_cap,is_public,description,website) VALUES (?,?,?,?,?,?,?,?,1,?,?)",
            [(c["id"], c["name"], c["ticker"], c["exchange"], c["cik"], c["sector"], c["industry"], c["market_cap"], c["description"], c["website"]) for c in COMPANIES]
        )
        # Themes
        conn.executemany(
            "INSERT OR REPLACE INTO themes (id,name,description,color) VALUES (?,?,?,?)",
            [(t["id"], t["name"], t["description"], t["color"]) for t in THEMES]
        )
        # Company themes
        conn.executemany(
            "INSERT OR REPLACE INTO company_themes (company_id,theme_id,relevance) VALUES (?,?,?)",
            COMPANY_THEMES
        )
        # Relationships
        for r in RELATIONSHIPS:
            doc_id = f"doc-{r[0]}-{r[1]}-{r[2]}"
            conn.execute(
                "INSERT OR REPLACE INTO documents (id,company_id,doc_type,title,source) VALUES (?,?,?,?,?)",
                (doc_id, r[0], "analysis", f"Relationship: {r[0]} → {r[1]}", "seed")
            )
            conn.execute(
                "INSERT OR REPLACE INTO relationships (src_company_id,dst_company_id,relation_type,confidence,evidence_doc_id,evidence_text,recency_weight,materiality_weight) VALUES (?,?,?,?,?,?,1.0,1.0)",
                (r[0], r[1], r[2], r[3], doc_id, r[4])
            )
        # Scores
        for s in _gen_scores():
            conn.execute(
                "INSERT INTO scores (company_id,overall_score,quality,growth,balance_sheet,valuation,partner_leverage,trend_exposure,evidence_freshness,bull_case,bear_case) VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                s
            )
        # Price history
        for cid, bp in BASE_PRICES.items():
            rows = _gen_price_history(cid, bp)
            conn.executemany(
                "INSERT OR REPLACE INTO price_history (company_id,date,open,high,low,close,volume,source) VALUES (?,?,?,?,?,?,?,?)",
                rows
            )
        # Watchlist (seed with well-known tickers)
        for cid in ["AAPL", "MSFT", "NVDA", "GOOGL", "AMZN", "TSLA", "TSM", "META"]:
            conn.execute("INSERT OR REPLACE INTO watchlist (company_id) VALUES (?)", (cid,))
        # Some mock news
        news_items = [
            ("news-1", "NVIDIA Reports Record Data Center Revenue", "NVIDIA posted record Q4 data center revenue driven by AI demand.", "https://example.com/nvda", "Reuters", "-3 days", 0.85, "positive"),
            ("news-2", "Apple Unveils Next-Gen M5 Chip", "Apple announced the M5 chip with enhanced AI capabilities.", "https://example.com/aapl-m5", "Bloomberg", "-2 days", 0.70, "positive"),
            ("news-3", "TSMC Expands Arizona Fab Construction", "TSMC accelerates US expansion with a third Arizona facility.", "https://example.com/tsm-az", "WSJ", "-1 day", 0.60, "positive"),
            ("news-4", "Microsoft Azure AI Revenue Grows 60%", "Azure AI services revenue surged 60% year-over-year.", "https://example.com/msft-ai", "CNBC", "-4 days", 0.80, "positive"),
            ("news-5", "SEC Investigates Tesla Autopilot Claims", "The SEC opened a new inquiry into Tesla's autonomous driving marketing.", "https://example.com/tsla-sec", "Reuters", "-1 day", -0.40, "negative"),
        ]
        for n in news_items:
            pub = (datetime.now() + timedelta(days=int(n[5].split()[0]))).strftime("%Y-%m-%d")
            conn.execute(
                "INSERT OR REPLACE INTO news (id,title,summary,url,source,published_at,sentiment_score,sentiment_label) VALUES (?,?,?,?,?,?,?,?)",
                (n[0], n[1], n[2], n[3], n[4], pub, n[6], n[7])
            )
        # Link news to companies
        news_companies = [("NVDA","news-1"), ("AAPL","news-2"), ("TSM","news-3"), ("MSFT","news-4"), ("TSLA","news-5")]
        conn.executemany("INSERT OR REPLACE INTO company_news (company_id,news_id) VALUES (?,?)", news_companies)

        conn.commit()
        logger.info(f"Seeded {len(COMPANIES)} companies, {len(RELATIONSHIPS)} relationships, {len(THEMES)} themes, price history, and watchlist")
    finally:
        conn.close()


if __name__ == "__main__":
    seed_all()
    print("✅ Database seeded")
