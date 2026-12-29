"""Schedules forecasting.ingestion.pipeline.backfill, triggered manually with a date range.

All logic lives in src/forecasting; this file only wires it up (AGENTS.md). Pass
`start` and `end` (ISO dates) as DAG run config when triggering from the Airflow UI
or CLI, e.g. `airflow dags trigger backfill --conf '{"start": "2024-01-01", "end": "2024-01-31"}'`.
"""

import pendulum
from airflow.decorators import dag, task

FORECASTING_VENV = "/opt/venvs/forecasting/bin/python"


@dag(
    dag_id="backfill",
    schedule=None,
    start_date=pendulum.datetime(2024, 1, 1, tz="Europe/Belgrade"),
    catchup=False,
    tags=["ingestion"],
)
def backfill_dag():
    @task.external_python(python=FORECASTING_VENV)
    def run_backfill(**context) -> None:
        from datetime import UTC, date, datetime

        from forecasting.config import get_settings
        from forecasting.ingestion.pipeline import backfill

        conf = context["dag_run"].conf
        country = conf.get("country", get_settings().default_country)
        start = date.fromisoformat(conf["start"])
        end = date.fromisoformat(conf["end"])
        backfill(country, start, end, datetime.now(UTC))

    run_backfill()


backfill_dag()
