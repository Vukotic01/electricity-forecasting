"""Run one day's ingestion: fetch load, forecast and weather, then upsert into Postgres.

Scheduled by dags/ingest_daily.py at 08:00 local time; runs identically by hand:
    uv run python scripts/ingest_daily.py RS
"""

import argparse
from datetime import UTC, datetime

from forecasting.config import get_settings
from forecasting.ingestion.pipeline import ingest_daily


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("country", nargs="?", default=get_settings().default_country)
    args = parser.parse_args()
    ingest_daily(args.country, datetime.now(UTC))


if __name__ == "__main__":
    main()
