-- Raw tables: one row per key, written by Python ingestion (docs/DATA_DICTIONARY.md).
-- Rerunning a load is a Postgres upsert, so this schema itself is also idempotent to apply.

CREATE SCHEMA IF NOT EXISTS raw;

CREATE TABLE IF NOT EXISTS raw.load_actual (
    country text NOT NULL,
    ts_utc timestamptz NOT NULL,
    load_mw double precision,
    retrieved_at timestamptz NOT NULL,
    PRIMARY KEY (country, ts_utc)
);

CREATE TABLE IF NOT EXISTS raw.load_forecast (
    country text NOT NULL,
    ts_utc timestamptz NOT NULL,
    forecast_mw double precision,
    retrieved_at timestamptz NOT NULL,
    PRIMARY KEY (country, ts_utc)
);

CREATE TABLE IF NOT EXISTS raw.weather (
    country text NOT NULL,
    city text NOT NULL,
    ts_utc timestamptz NOT NULL,
    lead_days smallint NOT NULL,
    temperature double precision,
    wind_speed double precision,
    cloud_cover double precision,
    retrieved_at timestamptz NOT NULL,
    PRIMARY KEY (country, city, ts_utc, lead_days)
);
