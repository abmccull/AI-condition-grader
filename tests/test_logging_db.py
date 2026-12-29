"""Tests for parameterized SQLite logging."""

from __future__ import annotations

from mintcondition.logging_db import (
    connect,
    init_cron_log,
    init_frontend_log,
    log_cron_card,
    log_error,
    log_event,
)


def test_frontend_event_log_accepts_quotes_in_url(tmp_path) -> None:
    db_path = tmp_path / "log.sql"
    conn = connect(db_path)
    init_frontend_log(conn)
    hostile_url = "https://www.ebay.com/itm/foo'; DROP TABLE event;--"
    log_event(conn, 1.0, "ebay", hostile_url, "Mint (PSA 9)")
    row = conn.execute("SELECT ebay_url, grade_assigned FROM event").fetchone()
    assert row["ebay_url"] == hostile_url
    assert row["grade_assigned"] == "Mint (PSA 9)"
    tables = {item[0] for item in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    assert "event" in tables
    conn.close()


def test_error_and_cron_logs_round_trip(tmp_path) -> None:
    error_conn = connect(tmp_path / "error.sql")
    init_frontend_log(error_conn)
    log_error(error_conn, 2.0, "boom", note="unit-test")
    error_row = error_conn.execute("SELECT stack_trace, note FROM error").fetchone()
    assert error_row["stack_trace"] == "boom"
    error_conn.close()

    cron_conn = connect(tmp_path / "cron.db")
    init_cron_log(cron_conn)
    log_cron_card(
        cron_conn,
        url="https://www.ebay.com/itm/example",
        grade=3,
        title="Example-Card",
        price=1.25,
        confidence=77.5,
        access_date_utc=3.0,
    )
    cron_row = cron_conn.execute("SELECT card_id, grade, title FROM cron").fetchone()
    assert cron_row["card_id"] == 1
    assert cron_row["grade"] == 3
    cron_conn.close()
