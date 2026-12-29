/* SQL to create the error log table if it does not exist. SQLite uses INTEGER PRIMARY KEY. */
CREATE TABLE IF NOT EXISTS error (
    error_id INTEGER PRIMARY KEY,
    time_utc REAL NOT NULL,
    stack_trace TEXT,
    note TEXT
);
