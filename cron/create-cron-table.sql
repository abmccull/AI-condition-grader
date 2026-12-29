/* SQL to create the nightly cron results table if it does not exist. */
CREATE TABLE IF NOT EXISTS cron (
    card_id INTEGER PRIMARY KEY,
    url TEXT,
    grade INTEGER,
    title TEXT,
    price REAL,
    confidence REAL,
    access_date_utc REAL
);
