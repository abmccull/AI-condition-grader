"""SQLite logging helpers using parameterized queries."""

from __future__ import annotations

import sqlite3
from pathlib import Path

EVENT_SCHEMA = """
CREATE TABLE IF NOT EXISTS event (
    event_id INTEGER PRIMARY KEY,
    time_utc REAL NOT NULL,
    upload_format TEXT,
    ebay_url TEXT,
    grade_assigned TEXT
);
"""

ERROR_SCHEMA = """
CREATE TABLE IF NOT EXISTS error (
    error_id INTEGER PRIMARY KEY,
    time_utc REAL NOT NULL,
    stack_trace TEXT,
    note TEXT
);
"""

CRON_SCHEMA = """
CREATE TABLE IF NOT EXISTS cron (
    card_id INTEGER PRIMARY KEY,
    url TEXT,
    grade INTEGER,
    title TEXT,
    price REAL,
    confidence REAL,
    access_date_utc REAL
);
"""


def connect(db_path: str | Path) -> sqlite3.Connection:
    conn = sqlite3.connect(str(db_path), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_frontend_log(conn: sqlite3.Connection) -> None:
    conn.execute(EVENT_SCHEMA)
    conn.execute(ERROR_SCHEMA)
    conn.commit()


def init_cron_log(conn: sqlite3.Connection) -> None:
    conn.execute(CRON_SCHEMA)
    conn.commit()


def log_event(
    conn: sqlite3.Connection,
    time_utc: float,
    upload_format: str,
    ebay_url: str | None,
    grade_assigned: str,
) -> None:
    conn.execute(
        """
        INSERT INTO event (time_utc, upload_format, ebay_url, grade_assigned)
        VALUES (?, ?, ?, ?)
        """,
        (time_utc, upload_format, ebay_url or "", grade_assigned),
    )
    conn.commit()


def log_error(conn: sqlite3.Connection, time_utc: float, stack_trace: str, note: str = "") -> None:
    conn.execute(
        """
        INSERT INTO error (time_utc, stack_trace, note)
        VALUES (?, ?, ?)
        """,
        (time_utc, stack_trace, note),
    )
    conn.commit()


def log_cron_card(
    conn: sqlite3.Connection,
    url: str,
    grade: int,
    title: str,
    price: float,
    confidence: float,
    access_date_utc: float,
) -> None:
    conn.execute(
        """
        INSERT INTO cron (url, grade, title, price, confidence, access_date_utc)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (url, grade, title, price, confidence, access_date_utc),
    )
    conn.commit()
