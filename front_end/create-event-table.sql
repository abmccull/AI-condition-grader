/* SQL to create the event log table if it does not exist. SQLite uses INTEGER PRIMARY KEY. */
CREATE TABLE IF NOT EXISTS event (
    event_id INTEGER PRIMARY KEY,
    time_utc REAL NOT NULL,
    upload_format TEXT,
    ebay_url TEXT,
    grade_assigned TEXT /* e.g. "Excellent (PSA 5)" */
);
