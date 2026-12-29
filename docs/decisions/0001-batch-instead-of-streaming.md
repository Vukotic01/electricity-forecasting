# 0001: Batch processing instead of streaming

**Status:** accepted · 29 December 2026

## Context

One country has about 26,000 hourly rows since January 2024. A forecast is needed once a day.

## Decision

Use daily batch jobs with Airflow, Postgres and dbt. Do not use Kafka or Spark.

## Consequences

- The system is simpler to run and fits on a laptop with 8 GB RAM.
- It cannot produce forecasts within the day. That is out of scope for version 1.
- Reconsider if the project needs sub-hourly updates or far more data.
