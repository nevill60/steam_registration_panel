from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator


@contextmanager
def connect(db_path: str) -> Iterator[sqlite3.Connection]:
    path = Path(db_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db(db_path: str) -> None:
    with connect(db_path) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS registrations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                display_name TEXT NOT NULL,
                email TEXT,
                steam_profile_url TEXT,
                comment TEXT,
                is_seen INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL DEFAULT (datetime('now'))
            )
            """
        )
        conn.execute("CREATE INDEX IF NOT EXISTS idx_reg_created_at ON registrations(created_at DESC)")


def create_registration(
    db_path: str,
    *,
    display_name: str,
    email: str | None,
    steam_profile_url: str | None,
    comment: str | None,
) -> int:
    with connect(db_path) as conn:
        cursor = conn.execute(
            """
            INSERT INTO registrations (display_name, email, steam_profile_url, comment)
            VALUES (?, ?, ?, ?)
            """,
            (display_name, email, steam_profile_url, comment),
        )
        return int(cursor.lastrowid)


def list_registrations(db_path: str, *, limit: int = 100) -> list[dict]:
    with connect(db_path) as conn:
        rows = conn.execute(
            """
            SELECT id, display_name, email, steam_profile_url, comment, is_seen, created_at
            FROM registrations
            ORDER BY id DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()
        return [dict(row) for row in rows]


def count_new_registrations(db_path: str) -> int:
    with connect(db_path) as conn:
        row = conn.execute("SELECT COUNT(*) AS c FROM registrations WHERE is_seen = 0").fetchone()
        return int(row["c"])


def mark_all_seen(db_path: str) -> None:
    with connect(db_path) as conn:
        conn.execute("UPDATE registrations SET is_seen = 1 WHERE is_seen = 0")
