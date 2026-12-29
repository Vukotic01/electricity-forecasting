-- ML tables: predictions and their scored accuracy (docs/DATA_DICTIONARY.md).
-- Populated starting phase 5 and 6; the schema is created now so phase 2 owns all table definitions.

CREATE SCHEMA IF NOT EXISTS ml;

CREATE TABLE IF NOT EXISTS ml.predictions (
    country text NOT NULL,
    ts_utc timestamptz NOT NULL,
    issue_date date NOT NULL,
    predicted_mw double precision NOT NULL,
    model_version text NOT NULL,
    issued_at timestamptz NOT NULL,
    is_backfill boolean NOT NULL,
    PRIMARY KEY (country, ts_utc, issue_date)
);

CREATE TABLE IF NOT EXISTS ml.daily_metrics (
    country text NOT NULL,
    target_date date NOT NULL,
    source text NOT NULL,
    mae double precision NOT NULL,
    mape double precision NOT NULL,
    hours_scored smallint NOT NULL,
    PRIMARY KEY (country, target_date, source)
);
