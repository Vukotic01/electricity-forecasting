"""Generate the dbt holiday seed for the configured country, from the `holidays` package.

docs/ROADMAP.md phase 3: "Holiday seed generated for the chosen country". Re-run this
whenever the country changes or a new year needs covering:
    uv run python scripts/generate_holiday_seed.py RS --start-year 2024 --end-year 2030
"""

import argparse
import csv
from pathlib import Path

import holidays

SEED_PATH = Path(__file__).resolve().parents[1] / "dbt" / "seeds" / "holidays.csv"


def generate(country: str, start_year: int, end_year: int) -> None:
    country_holidays = holidays.country_holidays(country, years=range(start_year, end_year + 1))
    rows = sorted((country, date.isoformat(), name) for date, name in country_holidays.items())

    SEED_PATH.parent.mkdir(parents=True, exist_ok=True)
    with SEED_PATH.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["country", "date", "name"])
        writer.writerows(rows)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("country")
    parser.add_argument("--start-year", type=int, required=True)
    parser.add_argument("--end-year", type=int, required=True)
    args = parser.parse_args()
    generate(args.country, args.start_year, args.end_year)


if __name__ == "__main__":
    main()
