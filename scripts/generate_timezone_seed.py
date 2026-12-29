"""Generate the dbt country-timezone seed from forecasting.ingestion.pipeline.COUNTRY_TZ.

Single-sourced so dbt computes local calendar features (AGENTS.md: "Calendar features
use the country's local time") for the same countries and zones ingestion uses:
    uv run python scripts/generate_timezone_seed.py
"""

import csv
from pathlib import Path

from forecasting.ingestion.pipeline import COUNTRY_TZ

SEED_PATH = Path(__file__).resolve().parents[1] / "dbt" / "seeds" / "country_timezones.csv"


def generate() -> None:
    SEED_PATH.parent.mkdir(parents=True, exist_ok=True)
    with SEED_PATH.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["country", "tz_name"])
        writer.writerows(sorted(COUNTRY_TZ.items()))


if __name__ == "__main__":
    generate()
