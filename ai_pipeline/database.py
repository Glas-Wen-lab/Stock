"""Lightweight database reader/writer for the AI pipeline."""
import sqlite3
from typing import List, Dict, Any, Optional
from config import DB_PATH

def dict_factory(cursor, row):
    d = {}
    for idx, col in enumerate(cursor.description):
        d[col[0]] = row[idx]
    return d

class DBConnection:
    def __init__(self):
        self.conn = sqlite3.connect(DB_PATH)
        self.conn.row_factory = dict_factory

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.conn.close()

    def get_company(self, ticker_or_id: str) -> Optional[Dict[str, Any]]:
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM companies WHERE id = ? OR ticker = ?", (ticker_or_id, ticker_or_id))
        return cursor.fetchone()

    def get_company_filings(self, company_id: str, limit: int = 5) -> List[Dict[str, Any]]:
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM documents WHERE company_id = ? ORDER BY filed_date DESC LIMIT ?", (company_id, limit))
        return cursor.fetchall()

    def get_company_news(self, company_id: str, limit: int = 10) -> List[Dict[str, Any]]:
        cursor = self.conn.cursor()
        cursor.execute(
            """SELECT n.* FROM news n 
               JOIN company_news cn ON n.id = cn.news_id 
               WHERE cn.company_id = ? 
               ORDER BY n.published_at DESC LIMIT ?""",
            (company_id, limit)
        )
        return cursor.fetchall()

    def get_company_score(self, company_id: str) -> Optional[Dict[str, Any]]:
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM scores WHERE company_id = ? ORDER BY scored_at DESC LIMIT 1", (company_id,))
        return cursor.fetchone()

    def save_relationships(self, relationships: List[Dict[str, Any]]):
        """Save extracted relationships to the database."""
        cursor = self.conn.cursor()
        for rel in relationships:
            cursor.execute("""
                INSERT INTO relationships 
                (src_company_id, dst_company_id, relation_type, confidence, evidence_doc_id, evidence_text, recency_weight, materiality_weight)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                rel["src_company_id"],
                rel["dst_company_id"],
                rel["relation_type"],
                rel["confidence"],
                rel.get("evidence_doc_id", "ai_extracted"),
                rel["evidence_text"],
                1.0, 
                1.0
            ))
        self.conn.commit()

    def save_memo(self, company_id: str, memo_text: str):
        """For now, we can store memos in a new table or just log them. We'll add a simple memo table."""
        cursor = self.conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS ai_memos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                company_id TEXT NOT NULL,
                memo_text TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        cursor.execute("INSERT INTO ai_memos (company_id, memo_text) VALUES (?, ?)", (company_id, memo_text))
        self.conn.commit()
