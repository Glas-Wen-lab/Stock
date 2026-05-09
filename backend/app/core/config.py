"""Core configuration loaded from environment variables."""

from pydantic_settings import BaseSettings
from pathlib import Path
import os


class Settings(BaseSettings):
    """Application settings loaded from .env file."""

    # Alpha Vantage
    alpha_vantage_api_key: str = "demo"

    # SEC EDGAR
    sec_edgar_user_agent: str = "EquityIntel user@example.com"

    # Moomoo OpenD
    moomoo_host: str = "127.0.0.1"
    moomoo_port: int = 11111

    # Database
    database_path: str = "data/equity_intel.db"

    # Logging
    log_level: str = "INFO"

    # Backend
    backend_host: str = "127.0.0.1"
    backend_port: int = 8000

    # Frontend
    frontend_port: int = 5173

    @property
    def database_url(self) -> str:
        return f"sqlite+aiosqlite:///{self.abs_database_path}"

    @property
    def abs_database_path(self) -> Path:
        """Absolute path to the database file."""
        root = Path(__file__).resolve().parent.parent.parent.parent
        return root / self.database_path

    model_config = {
        "env_file": str(Path(__file__).resolve().parent.parent.parent.parent / ".env"),
        "env_file_encoding": "utf-8",
        "extra": "ignore",
    }


# Singleton
settings = Settings()
