"""Fetch actual load and the official day-ahead forecast from ENTSO-E, with retries.

F1/F2/F3 in docs/SPECIFICATION.md: collected daily, kept raw in S3 with retrieval time,
and the last seven days are re-requested each run to pick up late corrections.
"""

from datetime import datetime, timedelta

import pandas as pd
import pyarrow as pa
from entsoe import EntsoePandasClient
from tenacity import retry, stop_after_attempt, wait_exponential

from forecasting.config import get_settings
from forecasting.ingestion import storage

RECHECK_DAYS = 7


def _client() -> EntsoePandasClient:
    return EntsoePandasClient(api_key=get_settings().entsoe_api_key.get_secret_value())


@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=30))
def _query_load(country: str, start: datetime, end: datetime) -> pd.Series:
    return _client().query_load(country, start=pd.Timestamp(start), end=pd.Timestamp(end))


@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=30))
def _query_load_forecast(country: str, start: datetime, end: datetime) -> pd.Series:
    return _client().query_load_forecast(country, start=pd.Timestamp(start), end=pd.Timestamp(end))


def to_table(
    series: pd.Series, country: str, value_column: str, retrieved_at: datetime
) -> pa.Table:
    """Validate a load series and shape it to match the raw.load_* table columns."""
    if (series < 0).any():
        raise ValueError(f"{value_column} has a negative value for {country}")

    frame = series.rename(value_column).reset_index()
    frame = frame.rename(columns={frame.columns[0]: "ts_utc"})
    frame["ts_utc"] = frame["ts_utc"].dt.tz_convert("UTC")
    frame.insert(0, "country", country)
    frame["retrieved_at"] = retrieved_at
    return pa.Table.from_pandas(frame, preserve_index=False)


def fetch_load(country: str, start: datetime, end: datetime, retrieved_at: datetime) -> str:
    """Fetch actual load for [start, end), validate it and append it to raw storage."""
    series = _query_load(country, start, end)
    table = to_table(series, country, "load_mw", retrieved_at)
    return storage.write_raw(f"raw/load_actual/{country}", table, retrieved_at)


def fetch_load_forecast(
    country: str, start: datetime, end: datetime, retrieved_at: datetime
) -> str:
    """Fetch the official day-ahead forecast for [start, end) and append it to raw storage."""
    series = _query_load_forecast(country, start, end)
    table = to_table(series, country, "forecast_mw", retrieved_at)
    return storage.write_raw(f"raw/load_forecast/{country}", table, retrieved_at)


def recheck_window(now: datetime) -> tuple[datetime, datetime]:
    """The last RECHECK_DAYS days, re-requested each run to catch late corrections (F3)."""
    return now - timedelta(days=RECHECK_DAYS), now
