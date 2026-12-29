"""Schedules forecasting.ingestion.pipeline.ingest_daily at 08:00 local time.

All logic lives in src/forecasting; this file only wires it to a schedule (AGENTS.md).
`dbt build` and triggering `forecast_daily` are added in phases 3 and 5
(docs/ARCHITECTURE.md's target design for this DAG).

The task runs in a separate virtual environment from Airflow's own dependencies
(docker/airflow/Dockerfile), so this project's pins never collide with Airflow's.
"""

import pendulum
from airflow.decorators import dag, task

FORECASTING_VENV = "/opt/venvs/forecasting/bin/python"


@dag(
    dag_id="ingest_daily",
    schedule="0 8 * * *",
    start_date=pendulum.datetime(2024, 1, 1, tz="Europe/Belgrade"),
    catchup=False,
    tags=["ingestion"],
)
def ingest_daily_dag():
    @task.external_python(python=FORECASTING_VENV)
    def ingest() -> None:
        from datetime import UTC, datetime

        from forecasting.config import get_settings
        from forecasting.ingestion.pipeline import ingest_daily

        ingest_daily(get_settings().default_country, datetime.now(UTC))

    ingest()


ingest_daily_dag()
