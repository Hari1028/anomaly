import os
import sqlite3
from pathlib import Path
from typing import Any, Dict, Optional, Tuple, List
from dotenv import load_dotenv

class DBClient:
    def __init__(self, env_path: str = ".env") -> None:
        load_dotenv(env_path)

        self.db_type = os.getenv("DB_TYPE", "sqlite")
        self.db_path = os.getenv("DB_PATH")

        if self.db_type == "sqlite" and not self.db_path:
            raise ValueError("DB_PATH must be set in .env for SQLite")

        self.conn: Optional[sqlite3.Connection] = None

    def connect(self) -> None:
        if self.conn is not None:
            return

        if self.db_type == "sqlite":
            self.conn = sqlite3.connect(self.db_path)
            self.conn.row_factory = sqlite3.Row
        else:
            raise NotImplementedError(f"DB type {self.db_type} not implemented yet.")

    def close(self) -> None:
        if self.conn is not None:
            self.conn.close()
            self.conn = None

    # --- Context Manager Support ---
    def __enter__(self):
        self.connect()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()

    # --- Query Helpers ---
    def execute(self, query: str, params=None, commit=False):
        self.connect()
        cursor = self.conn.cursor()
        cursor.execute(query, params or ())
        if commit:
            self.conn.commit()

    def fetch_all(self, query: str, params=None):
        self.connect()
        cursor = self.conn.cursor()
        cursor.execute(query, params or ())
        return cursor.fetchall()

    def fetch_one(self, query: str, params=None):
        self.connect()
        cursor = self.conn.cursor()
        cursor.execute(query, params or ())
        return cursor.fetchone()
