"""Measure how complete ENTSO-E and Open-Meteo data are for a candidate country.

Used once, by `scripts/check_coverage.py`, to choose the first country for Phase 1
(docs/ROADMAP.md). Not part of the daily pipeline.
"""

from collections.abc import Iterable
from datetime import UTC, datetime

import pandas as pd
import requests
from entsoe import EntsoePandasClient

OPEN_METEO_URL = "https://previous-runs-api.open-meteo.com/v1/forecast"

COUNTRY_TZ = {
    "RS": "Europe/Belgrade",
    "HU": "Europe/Budapest",
    "RO": "Europe/Bucharest",
}

# Capital city coordinates, for this rough check only.
# Phase 3 weights weather by population across each country's largest cities.
COUNTRY_COORDS = {
    "RS": (44.80, 20.47),
    "HU": (47.50, 19.05),
    "RO": (44.43, 26.10),
}


def missing_hours(expected: list[datetime], present: Iterable[datetime]) -> list[datetime]:
    """Return the expected hours that are absent from `present`, in order."""
    present_set = set(present)
    return [hour for hour in expected if hour not in present_set]


def _hourly_present(series: pd.Series) -> list[datetime]:
    """Collapse a sub-hourly UTC series to the hours that have at least one value."""
    hourly = series.resample("1h").mean()
    return [ts.to_pydatetime() for ts, value in hourly.items() if pd.notna(value)]


def parse_weather_hours(payload: dict) -> list[datetime]:
    """Pull the UTC hours with a non-null value out of an Open-Meteo response body."""
    hourly = payload["hourly"]
    variable = next(key for key in hourly if key != "time")
    return [
        datetime.fromisoformat(time).replace(tzinfo=UTC)
        for time, value in zip(hourly["time"], hourly[variable], strict=True)
        if value is not None
    ]


def fetch_load_hours(country: str, start: datetime, end: datetime, api_key: str) -> list[datetime]:
    """Hours with an actual load value, as UTC datetimes."""
    client = EntsoePandasClient(api_key=api_key)
    series = client.query_load(country, start=pd.Timestamp(start), end=pd.Timestamp(end))
    return _hourly_present(series.tz_convert("UTC"))


def fetch_load_forecast_hours(
    country: str, start: datetime, end: datetime, api_key: str
) -> list[datetime]:
    """Hours with an official day-ahead load forecast value, as UTC datetimes."""
    client = EntsoePandasClient(api_key=api_key)
    series = client.query_load_forecast(country, start=pd.Timestamp(start), end=pd.Timestamp(end))
    return _hourly_present(series.tz_convert("UTC"))


def fetch_weather_hours(country: str, start: datetime, end: datetime) -> list[datetime]:
    """Hours with a temperature value predicted two days ahead, as UTC datetimes."""
    latitude, longitude = COUNTRY_COORDS[country]
    response = requests.get(
        OPEN_METEO_URL,
        params={
            "latitude": latitude,
            "longitude": longitude,
            "hourly": "temperature_2m_previous_day2",
            "start_date": start.date().isoformat(),
            "end_date": end.date().isoformat(),
            "timezone": "UTC",
        },
        timeout=30,
    )
    response.raise_for_status()
    return parse_weather_hours(response.json())
