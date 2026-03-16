"""
SQLite database helpers for StudyGenie.
"""

from pathlib import Path
import sqlite3

import bcrypt

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "database.db"
SCHEMA_PATH = BASE_DIR / "schema.sql"
SEED_PATH = BASE_DIR / "seed.sql"


def get_db() -> sqlite3.Connection:
    """Return a SQLite connection with row access and foreign keys enabled."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def query_db(sql: str, params: tuple = ()) -> list:
    """Run a SELECT query and return all rows."""
    with get_db() as conn:
        return conn.execute(sql, params).fetchall()


def execute_db(sql: str, params: tuple = ()) -> int:
    """Run a write query and return the last inserted row id."""
    with get_db() as conn:
        cur = conn.execute(sql, params)
        conn.commit()
        return cur.lastrowid


def _hash_plaintext_passwords(conn: sqlite3.Connection, table: str, id_column: str) -> None:
    rows = conn.execute(f"SELECT {id_column}, password FROM {table}").fetchall()
    for row in rows:
        password = row["password"]
        if password.startswith("$2"):
            continue
        hashed = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")
        conn.execute(
            f"UPDATE {table} SET password = ? WHERE {id_column} = ?",
            (hashed, row[id_column]),
        )


def init_db(force: bool = False) -> None:
    """Create schema and seed data when the database does not already exist."""
    if DB_PATH.exists() and not force:
        return

    with get_db() as conn:
        conn.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))
        conn.executescript(SEED_PATH.read_text(encoding="utf-8"))
        _hash_plaintext_passwords(conn, "students", "student_id")
        _hash_plaintext_passwords(conn, "admin_users", "admin_id")
        conn.commit()
