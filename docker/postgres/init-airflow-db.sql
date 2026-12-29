-- Runs once, when the Postgres data directory is first initialized.
-- Airflow needs its own metadata database, kept separate from the forecasting schema.
CREATE DATABASE airflow;
