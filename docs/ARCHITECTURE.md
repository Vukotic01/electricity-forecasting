# Architecture

This is the target design. The [roadmap](ROADMAP.md) shows what is built.

```mermaid
flowchart TD
    E[ENTSO-E API] --> R[(S3 raw layer)]
    W[Open-Meteo API] --> R
    R --> P[(Postgres raw tables)]
    P --> D[dbt models and tests]
    D --> F[(fct_features)]
    F --> T[Train, backtest, promote]
    T --> M[MLflow registry]
    F --> I[Daily forecast]
    M --> I
    I --> O[(ml.predictions)]
    O --> N[Monitoring]
    D --> N
    N -. high error .-> T
    O --> A[FastAPI]
    A --> S[Streamlit]
```

## Boundaries

- Jobs exchange data only through S3, Postgres and MLflow. They do not call each other.
- Airflow decides when a job runs. The logic lives in `src/forecasting`.
- `fct_features` is the contract between the data pipeline and the ML code.
- The API only reads Postgres, so stored forecasts survive an ingestion or training failure.

## What calls what

| Caller | Calls | Writes to |
| --- | --- | --- |
| `ingest_daily` | `entsoe.py`, `weather.py`, `loader.py`, dbt | S3, `raw.*`, `analytics.*` |
| `forecast_daily` | `predict.py` | `ml.predictions` |
| `monitor_daily` | `metrics.py`, `drift.py`, `alerts.py` | `ml.daily_metrics`, S3 reports |
| `retrain` | `train.py`, `backtest.py`, `promote.py` | MLflow |
| Streamlit | FastAPI | Nothing |
| FastAPI | Postgres | Nothing |

## Planned file layout

```text
dags/                       ingest_daily, forecast_daily, monitor_daily, retrain, backfill
src/forecasting/
  config.py                 settings                          (exists)
  db.py                     Postgres connection               (phase 2)
  timeutils.py              local days and clock changes      (phase 1)
  ingestion/                entsoe, weather, storage, loader  (phase 2)
  training/                 dataset, baseline, train, backtest (phase 4); promote (phases 4, 6)
  inference/                predict                           (phase 5)
  monitoring/               metrics, drift, alerts            (phase 6)
scripts/                    check_coverage                    (phase 1)
sql/                        raw and ml table definitions      (phase 2)
dbt/models/                                                   (phase 3)
  staging/                  stg_load, stg_load_forecast, stg_weather
  intermediate/             int_load_hourly
  marts/                    fct_features, fct_forecast_accuracy
api/                        main, schemas, queries            (phase 5)
dashboard/                  app                               (phase 5)
infra/terraform/            S3, server, access policies       (phase 7)
```

## Runtime

| Service | Development | Production |
| --- | --- | --- |
| Postgres | Docker | Same server |
| Object storage | MinIO | AWS S3 |
| MLflow | Added in phase 4 | Private |
| Airflow | Added in phase 2, LocalExecutor | Private |
| API and dashboard | Added in phase 5 | Public, HTTPS |
