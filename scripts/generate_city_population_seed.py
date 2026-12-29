"""Generate the dbt city-population seed from forecasting.ingestion.weather.CITIES.

Single-sourced so the populations used to weight weather in dbt (phase 3) always
match the cities actually fetched in ingestion (phase 2):
    uv run python scripts/generate_city_population_seed.py
"""

import csv
from pathlib import Path

from forecasting.ingestion.weather import CITIES

SEED_PATH = Path(__file__).resolve().parents[1] / "dbt" / "seeds" / "city_populations.csv"


def generate() -> None:
    rows = [
        (country, city, population)
        for country, cities in CITIES.items()
        for city, _lat, _lon, population in cities
    ]

    SEED_PATH.parent.mkdir(parents=True, exist_ok=True)
    with SEED_PATH.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["country", "city", "population"])
        writer.writerows(rows)


if __name__ == "__main__":
    generate()
