"""Equity Intelligence App — FastAPI entry point."""

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.db.session import init_db
from app.db.seed import seed_all
from app.core.logging import logger
from app.api.routes.all_routes import (
    health_router, companies_router, prices_router,
    filings_router, news_router, partners_router,
    scores_router, watchlist_router, search_router, themes_router,
)
import os


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize database on startup."""
    logger.info("Starting Equity Intelligence App...")
    db_path = os.path.join(os.path.dirname(__file__), "..", "..", "data", "equity_intel.db")
    if not os.path.exists(db_path):
        logger.info("Database not found — initializing and seeding...")
        seed_all()
    else:
        init_db()  # Apply any new migrations
    logger.info("App ready")
    yield
    logger.info("Shutting down...")


app = FastAPI(
    title="Equity Intelligence API",
    description="Local-first equity research and partner graph analysis",
    version="0.1.0",
    lifespan=lifespan,
)

# CORS for local frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173", "http://0.0.0.0:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register all routes
app.include_router(health_router)
app.include_router(companies_router)
app.include_router(prices_router)
app.include_router(filings_router)
app.include_router(news_router)
app.include_router(partners_router)
app.include_router(scores_router)
app.include_router(watchlist_router)
app.include_router(search_router)
app.include_router(themes_router)
