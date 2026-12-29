# Electricity Demand Forecasting Platform

Forecasts a country's electricity demand for every hour of the next day, then scores itself once actual demand is known.

**Status:** project setup. The pipeline, model, API and dashboard are not built yet; see the [roadmap](docs/ROADMAP.md).

## What it will do

1. Collect demand from ENTSO-E and weather forecasts from Open-Meteo every morning.
2. Build tested feature tables with dbt.
3. Forecast tomorrow's hourly demand with a versioned LightGBM model.
4. Compare each forecast with actual demand and the official day-ahead forecast.
5. Retrain when accuracy drops, and replace the model only if the new one is better.

## Stack

Python · PostgreSQL · S3/MinIO · Airflow · dbt · LightGBM · MLflow · FastAPI · Streamlit · Docker · GitHub Actions · Terraform

## Quick start

You need Docker, `make` and [uv](https://docs.astral.sh/uv/). On Windows, run the commands inside WSL2.

```bash
cp .env.example .env
make setup
make test
make up
```

This starts Postgres and MinIO. MinIO's console is at <http://localhost:9001>; the login is in `.env`.

Next, follow phase 1 in the [roadmap](docs/ROADMAP.md).

## Documentation

| File | Contents |
| --- | --- |
| [Specification](docs/SPECIFICATION.md) | Requirements, data, ML rules, API and acceptance criteria |
| [Architecture](docs/ARCHITECTURE.md) | Components, data flow and what calls what |
| [Roadmap](docs/ROADMAP.md) | Tasks by phase, with completion checks |
| [Data dictionary](docs/DATA_DICTIONARY.md) | Tables, columns and units |
| [Runbook](docs/RUNBOOK.md) | Operating and fixing the system |
| [Model card](docs/MODEL_CARD.md) | Template for the first trained model |
| [Decisions](docs/decisions/) | Why the main technical choices were made |
| [AGENTS.md](AGENTS.md) | Rules for AI coding assistants |

## Results

To be added after phase 4, from real runs only.
