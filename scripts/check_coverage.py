"""Count missing hours of actual load, official forecast and weather for a candidate country.

Phase 1 of docs/ROADMAP.md: the first country is chosen from this measured coverage,
not assumed.

Usage:
    uv run python scripts/check_coverage.py RS --start 2024-01-01 --end 2024-01-31

The load and forecast checks need ENTSOE_API_KEY (see .env.example); the weather
check does not.
"""

import argparse
from datetime import date, timedelta

from forecasting.config import get_settings
from forecasting.coverage import (
    COUNTRY_TZ,
    fetch_load_forecast_hours,
    fetch_load_hours,
    fetch_weather_hours,
    missing_hours,
)
from forecasting.timeutils import local_day_bounds, local_day_hours


def _expected_hours(country: str, start: date, end: date) -> list:
    tz = COUNTRY_TZ[country]
    hours = []
    day = start
    while day <= end:
        hours.extend(local_day_hours(day, tz))
        day += timedelta(days=1)
    return hours


def _report(name: str, expected: list, present: list) -> None:
    missing = missing_hours(expected, present)
    pct = 100 * len(missing) / len(expected) if expected else 0.0
    print(f"{name}: {len(missing)}/{len(expected)} hours missing ({pct:.1f}%)")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("country", choices=sorted(COUNTRY_TZ))
    parser.add_argument("--start", type=date.fromisoformat, required=True)
    parser.add_argument("--end", type=date.fromisoformat, required=True)
    args = parser.parse_args()

    tz = COUNTRY_TZ[args.country]
    expected = _expected_hours(args.country, args.start, args.end)
    start_utc, _ = local_day_bounds(args.start, tz)
    _, end_utc = local_day_bounds(args.end, tz)

    api_key = get_settings().entsoe_api_key.get_secret_value()
    if api_key:
        _report(
            "actual load",
            expected,
            fetch_load_hours(args.country, start_utc, end_utc, api_key),
        )
        _report(
            "official forecast",
            expected,
            fetch_load_forecast_hours(args.country, start_utc, end_utc, api_key),
        )
    else:
        print("ENTSOE_API_KEY is not set; skipping the load and forecast checks.")

    _report("weather", expected, fetch_weather_hours(args.country, start_utc, end_utc))


if __name__ == "__main__":
    main()
