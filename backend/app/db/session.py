"""Database session management and initialization."""

import sqlite3
import os
from pathlib import Path
from app.core.config import settings
from app.core.logging import logger


def get_db_path() -> Path:
    """Get the absolute path to the database file."""
    return settings.abs_database_path


def get_connection() -> sqlite3.Connection:
    """Get a new database connection."""
    db_path = get_db_path()
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    return conn


def init_db():
    """Initialize the database schema from migration files."""
    migrations_dir = Path(__file__).parent / "migrations"
    conn = get_connection()

    try:
        for sql_file in sorted(migrations_dir.glob("*.sql")):
            logger.info(f"Applying migration: {sql_file.name}")
            with open(sql_file, "r") as f:
                conn.executescript(f.read())
        conn.commit()
        logger.info("Database initialized successfully")
    except Exception as e:
        logger.error(f"Database initialization failed: {e}")
        raise
    finally:
        conn.close()


def query_db(sql: str, params: tuple = (), one: bool = False):
    """Execute a query and return results as list of dicts."""
    conn = get_connection()
    try:
        cursor = conn.execute(sql, params)
        rows = cursor.fetchall()
        if one:
            return dict(rows[0]) if rows else None
        return [dict(row) for row in rows]
    finally:
        conn.close()


def execute_db(sql: str, params: tuple = ()) -> int:
    """Execute a write operation and return lastrowid."""
    conn = get_connection()
    try:
        cursor = conn.execute(sql, params)
        conn.commit()
        return cursor.lastrowid
    finally:
        conn.close()


def execute_many_db(sql: str, params_list: list) -> int:
    """Execute a batch write operation."""
    conn = get_connection()
    try:
        cursor = conn.executemany(sql, params_list)
        conn.commit()
        return cursor.rowcount
    finally:
        conn.close()


if __name__ == "__main__":
    init_db()
    print("✅ Database initialized")
