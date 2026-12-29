"""Fetch weather forecasts for each country's largest cities from Open-Meteo, with retries.

docs/SPECIFICATION.md section 5: weather is averaged over the largest cities, weighted
by population; that weighting happens in dbt (phase 3), this module only fetches and
saves the raw per-city values. The `_previous_day2` suffix is used in both training and
prediction, so the model only ever sees a forecast made 48 hours before the valid time.
"""

from datetime import date, datetime

import pandas as pd
import pyarrow as pa
import requests
from tenacity import retry, stop_after_attempt, wait_exponential

from forecasting.ingestion import storage

OPEN_METEO_URL = "https://previous-runs-api.open-meteo.com/v1/forecast"
LEAD_DAYS = 2

VARIABLES = {
    "temperature": "temperature_2m_previous_day2",
    "wind_speed": "wind_speed_10m_previous_day2",
    "cloud_cover": "cloud_cover_previous_day2",
}

# City, latitude, longitude, approximate population (used to weight cities in phase 3).
CITIES = {
    "RS": [
        ("Belgrade", 44.80, 20.47, 1_166_763),
        ("Novi Sad", 45.27, 19.83, 250_439),
        ("Nis", 43.32, 21.90, 183_164),
    ],
    "HU": [
        ("Budapest", 47.50, 19.05, 1_752_286),
        ("Debrecen", 47.53, 21.64, 201_432),
        ("Szeged", 46.25, 20.15, 160_766),
    ],
    "RO": [
        ("Bucharest", 44.43, 26.10, 1_716_983),
        ("Cluj-Napoca", 46.77, 23.60, 324_576),
        ("Timisoara", 45.75, 21.23, 250_849),
    ],
}


@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=30))
def _fetch_city(latitude: float, longitude: float, start: date, end: date) -> dict:
    response = requests.get(
        OPEN_METEO_URL,
        params={
            "latitude": latitude,
            "longitude": longitude,
            "hourly": ",".join(VARIABLES.values()),
            "start_date": start.isoformat(),
            "end_date": end.isoformat(),
            "timezone": "UTC",
        },
        timeout=30,
    )
    response.raise_for_status()
    return response.json()["hourly"]


def to_table(payload: dict, country: str, city: str, retrieved_at: datetime) -> pa.Table:
    """Validate one city's response and shape it to match the raw.weather table columns."""
    frame = pd.DataFrame({"ts_utc": pd.to_datetime(payload["time"], utc=True)})
    for column, variable in VARIABLES.items():
        frame[column] = payload[variable]

    cloud_cover = frame["cloud_cover"].dropna()
    if cloud_cover.lt(0).any() or cloud_cover.gt(100).any():
        raise ValueError(f"cloud_cover out of [0, 100] range for {country}/{city}")

    frame.insert(0, "country", country)
    frame.insert(1, "city", city)
    frame["lead_days"] = LEAD_DAYS
    frame["retrieved_at"] = retrieved_at
    return pa.Table.from_pandas(frame, preserve_index=False)


def fetch_weather(country: str, start: date, end: date, retrieved_at: datetime) -> list[str]:
    """Fetch this country's cities, validate each and append them to raw storage."""
    keys = []
    for city, latitude, longitude, _population in CITIES[country]:
        payload = _fetch_city(latitude, longitude, start, end)
        table = to_table(payload, country, city, retrieved_at)
        keys.append(storage.write_raw(f"raw/weather/{country}/{city}", table, retrieved_at))
    return keys
