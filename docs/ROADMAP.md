# Roadmap

Finish each phase before starting the next. After phase 5 the project is ready to show.

## Phase 0: Project setup

- [x] Repository structure, settings and documentation
- [x] Docker Compose for Postgres and MinIO
- [x] Linting, tests and CI workflow
- [ ] `make up` works on the development laptop
- [ ] First CI run passes on GitHub

## Phase 1: Data check

- [ ] Get an ENTSO-E API token
- [x] `timeutils.py`: local day boundaries, tested on days with 23 and 25 hours
- [x] `scripts/check_coverage.py`: count missing hours for actual load, official forecast and weather
- [ ] Run the check for Serbia and Hungary
- [ ] Confirm `_previous_day2` covers every hour of tomorrow at 08:00
- [ ] Check the data terms for a public dashboard
- [ ] Record the first country in `docs/decisions/`

**Done when** the first country is chosen from measured coverage.

## Phase 2: Ingestion

- [x] SQL definitions for the `raw` and `ml` tables, and `db.py`
- [x] `storage.py`: write and read append-only Parquet files
- [x] `entsoe.py` and `weather.py`: fetch, validate and save, with retries
- [x] `loader.py`: upsert the newest file for each key
- [ ] Airflow image and Compose profile, with a separate virtual environment for project code — written, not yet verified booting (needs a real run of `docker compose --profile airflow up`)
- [ ] `ingest_daily` and `backfill` DAGs — written, depends on the Airflow item above being verified
- [x] Test: loading the same file twice does not change the row count

**Done when** history from January 2024 is loaded and a rerun adds no rows. Not yet: no ENTSO-E token, so no real data has been loaded (built assuming RS; still pending Phase 1's actual country check).

## Phase 3: Transformation

- [x] dbt project and a CI step for it
- [x] Holiday seed generated for the chosen country
- [x] Staging models: types, UTC and duplicates
- [x] `int_load_hourly`: hourly mean and `is_missing`
- [x] `fct_features`: includes tomorrow's rows with an empty target
- [x] dbt tests: unique keys, required columns, plausible ranges and missing hours
- [x] Test: features use nothing published after the issue time

**Done when** `dbt build` passes on the full history. `dbt build` passes now (47/47), but against empty raw tables — there is no history yet.

## Phase 4: Model

- [ ] MLflow service in Docker Compose
- [ ] `dataset.py`: chronological splits
- [ ] `baseline.py`: seasonal naive forecast
- [ ] `train.py` and `backtest.py`, logged to MLflow
- [ ] `promote.py`: first-model rule
- [ ] Complete `docs/MODEL_CARD.md` from the real run

**Done when** LightGBM beats the baseline on the holdout.

## Phase 5: Forecast and serving

- [ ] `predict.py` and `forecast_daily`
- [ ] FastAPI endpoints with response tests
- [ ] Streamlit dashboard
- [ ] Add results and a screenshot to the README

**Done when** tomorrow's forecast appears on the dashboard after an unattended run.

## Phase 6: Monitoring

- [ ] `metrics.py` and `fct_forecast_accuracy`
- [ ] `drift.py` with a same-season reference
- [ ] `alerts.py`
- [ ] `monitor_daily` and `retrain`
- [ ] Complete promotion rule and a test that a weaker model is rejected

**Done when** daily scoring works and a test retrain is accepted or rejected correctly.

## Phase 7: Production

- [ ] Choose a server and record the cost
- [ ] Terraform for S3, server and access policies
- [ ] HTTPS, private internal services and daily backups
- [ ] Deployment workflow with a health check and rollback
- [ ] 30 consecutive unattended days
