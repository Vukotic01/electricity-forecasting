"""Orchestrates one ingestion run: fetch, validate, save raw, then upsert into Postgres.

Called by scripts/ingest_daily.py and scripts/backfill.py, and by the Airflow DAGs of
the same names. Every step also runs directly from the command line (AGENTS.md).
"""

from datetime import date, datetime, timedelta

from forecasting import db
from forecasting.ingestion import entsoe, loader, storage, weather
from forecasting.ingestion.weather import CITIES
from forecasting.timeutils import local_day_bounds

COUNTRY_TZ = {"RS": "Europe/Belgrade", "HU": "Europe/Budapest", "RO": "Europe/Bucharest"}


def ingest_range(country: str, start: date, end: date, retrieved_at: datetime) -> None:
    """Fetch and load actual load, the official forecast and weather for [start, end]."""
    db.apply_schema()
    storage.ensure_bucket()
    tz = COUNTRY_TZ[country]
    start_utc, _ = local_day_bounds(start, tz)
    _, end_utc = local_day_bounds(end, tz)

    entsoe.fetch_load(country, start_utc, end_utc, retrieved_at)
    entsoe.fetch_load_forecast(country, start_utc, end_utc, retrieved_at)
    weather.fetch_weather(country, start, end, retrieved_at)

    loader.load_latest(f"raw/load_actual/{country}", "load_actual")
    loader.load_latest(f"raw/load_forecast/{country}", "load_forecast")
    for city, *_rest in CITIES[country]:
        loader.load_latest(f"raw/weather/{country}/{city}", "weather")


def ingest_daily(country: str, now: datetime) -> None:
    """Fetch yesterday through tomorrow, re-requesting the last 7 days to catch corrections (F3)."""
    recheck_start, _ = entsoe.recheck_window(now)
    ingest_range(country, recheck_start.date(), (now + timedelta(days=1)).date(), now)


def backfill(country: str, start: date, end: date, now: datetime) -> None:
    """Load one historical date range (docs/ROADMAP.md phase 2, manual backfill)."""
    ingest_range(country, start, end, now)
