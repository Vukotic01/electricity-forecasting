# Project specification

Version 1.0 · 29 December 2026

## 1. Purpose

The platform forecasts national electricity demand for every hour of the next local calendar day. Demand forecasts like this help grid operators plan generation, suppliers buy energy and large consumers move flexible load.

This is a portfolio project, not an operational grid tool. It should demonstrate a reliable data pipeline and a complete ML lifecycle.

## 2. Scope

**In scope for version 1**

- One country: Serbia if its data passes the phase 1 check, otherwise Hungary or Romania
- History from January 2024 and daily updates
- One forecast per day, for the next local day
- Accuracy tracking, retraining, a read-only API and a public dashboard

**Out of scope**

- Streaming, price forecasts and household-level demand
- Horizons beyond one day
- User accounts

## 3. Success criteria

| ID | Criterion |
| --- | --- |
| S1 | The model has a lower MAE than the seasonal naive baseline on a 28-day holdout |
| S2 | Model and official forecast accuracy are reported for the same hours; beating the official forecast is not required |
| S3 | The system runs unattended for 30 consecutive days and issues at least 95% of forecasts by 10:00 local time |
| S4 | Rerunning any date adds no duplicate rows |
| S5 | A new developer can start the core stack from the README on a laptop with 8 GB RAM |

## 4. Functional requirements

| ID | Requirement |
| --- | --- |
| F1 | Collect actual load, the official forecast and weather forecasts every day |
| F2 | Keep every raw response in S3 with its retrieval time |
| F3 | Request the last seven days again on each run, to pick up late and corrected values |
| F4 | Load any historical period with a manual backfill |
| F5 | Stop before forecasting if a data test fails |
| F6 | Store every forecast with its model version and issue time |
| F7 | Score each forecast once actual values are available |
| F8 | Replace the production model only when a candidate meets the promotion rule |
| F9 | Allow rollback to an earlier model without a code change |
| F10 | Show forecasts and accuracy through the API and dashboard |

## 5. Data sources

| Dataset | Source | Use |
| --- | --- | --- |
| Actual total load | ENTSO-E, `query_load` | Target and lag features |
| Official day-ahead load forecast | ENTSO-E, `query_load_forecast` | Benchmark only |
| Weather forecast | [Open-Meteo Previous Runs API](https://open-meteo.com/en/docs/previous-runs-api) | Temperature, wind speed and cloud cover |
| Public holidays | Python `holidays` package | Calendar features |

The `_previous_day2` suffix returns a weather value predicted 48 hours before its valid time. Training and prediction both use it, so the model sees the same kind of input in each.

EU rules require actual load within one hour of the operating period. The official forecast is due two hours before market gate closure ([Regulation 543/2013, Article 6](https://www.legislation.gov.uk/eur/2013/543/article/6/data.html)). It may be missing at 08:00, so a later run collects it before scoring.

Weather is averaged over the largest cities, weighted by population.

## 6. Data rules

- Timestamps are stored in UTC. Calendar features use local time.
- A local day has 23, 24 or 25 hours.
- Load published every 15 or 30 minutes is averaged to one hour.
- An hour is marked `is_missing` if it has no value at all.
- Missing actual values are not filled for training or scoring.
- Raw files are append-only. Postgres keeps the latest value for each key.

Tables are defined in the [data dictionary](DATA_DICTIONARY.md).

## 7. Pipelines

Times are local to the forecast country.

| DAG | Trigger | Steps |
| --- | --- | --- |
| `ingest_daily` | 08:00 | Extract → load → `dbt build` → trigger forecast |
| `forecast_daily` | Successful ingest | Check inputs → load champion → write forecast |
| `monitor_daily` | 10:00 | Refresh official forecast → score → drift report → trigger retraining if needed |
| `retrain` | Monthly or by `monitor_daily` | Train → backtest → compare → promote or reject |
| `backfill` | Manual | Extract and load by month → `dbt build` |

API calls are retried three times with exponential backoff. A forecast created after its target day began is marked `is_backfill` and excluded from accuracy figures.

Example: the forecast issued on 30 December covers 31 December and is scored on 1 January.

## 8. Machine learning

### Features

| Group | Columns | Version |
| --- | --- | --- |
| Past demand | `load_lag_48h`, `load_lag_168h` | First model |
| Weather | `temperature` | First model |
| Calendar | `hour`, `day_of_week`, `is_holiday` | First model |
| Past demand | `load_avg_7d`, ending two days before the target date | Candidate |
| Weather | `wind_speed`, `cloud_cover`, `heating_degree` (below 15 °C), `cooling_degree` (above 22 °C) | Candidate |
| Calendar | `month`, `is_weekend`, `is_day_before_holiday` | Candidate |

A candidate feature is kept only if it reduces validation MAE.

### Leakage rules

- Demand lags are at least 48 hours, because part of today's demand is unknown at 08:00.
- Measured weather is never used, because only a forecast exists for tomorrow.
- The official forecast is never a feature.

### Training and evaluation

1. Reserve the latest 28 complete days as the holdout.
2. Tune on earlier data with four expanding-window folds of 28 days.
3. Train the candidate on all data before the holdout.
4. Score the candidate, seasonal naive baseline and official forecast on the same hours.
5. Log parameters, metrics, features, data range and Git commit to MLflow.

The seasonal naive baseline repeats the value from 168 hours earlier. MAE selects the model; MAPE is reported for readability.

### Promotion

- The first model must beat the seasonal naive baseline.
- A later candidate must improve on the champion's holdout MAE by at least 1%.
- The champion is scored on the forecasts it issued in production. Until 28 days of these exist, its configuration is retrained with the candidate's cutoff.
- An accepted model is retrained on all available data and given the MLflow alias `champion`.

## 9. Monitoring

| Check | Rule | Action |
| --- | --- | --- |
| Forecast error | 7-day MAPE above 1.25 × the champion's holdout MAPE | Retrain, at most once every 7 days |
| Input drift | Last 28 days against the same season in earlier data | Save a report |
| Data freshness | No new actual values for 24 hours | Alert |
| Forecast delivery | No forecast for tomorrow by 10:00 | Alert |

Drift does not trigger retraining. The thresholds are starting values to review after one month of live data.

## 10. API

| Endpoint | Returns |
| --- | --- |
| `GET /forecast?country=RS&date=2026-12-30` | Hourly forecast in MW, model version and issue time |
| `GET /accuracy?country=RS&days=30` | MAE and MAPE for the model and official forecast |
| `GET /health` | Database status and latest forecast time |

A missing forecast returns 404. Invalid parameters return 422.

## 11. Dashboard

1. **Tomorrow:** hourly forecast and expected peak hour
2. **Recent days:** model forecast, official forecast and actual demand
3. **Accuracy:** 30-day error for the model and official forecast, with model changes marked

## 12. Non-functional requirements

- **Memory:** the core development stack fits on a laptop with 8 GB RAM.
- **Security:** only the API and dashboard are public. Secrets come from environment variables.
- **Backups:** a daily `pg_dump` is stored in S3 in production.
- **Quality:** linting, tests and dbt validation run on every pull request.

## 13. Open questions

- [ ] Is Serbia's data complete enough for version 1?
- [ ] Does Open-Meteo return `_previous_day2` for every hour of tomorrow at 08:00?
- [ ] Do the ENTSO-E and Open-Meteo terms allow a public dashboard, and what attribution is needed?
- [ ] Should production run on EC2 or a cheaper VPS?
