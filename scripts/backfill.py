"""Load one historical date range: fetch load, forecast and weather, then upsert.

Manual use only (docs/ROADMAP.md phase 2, "backfill"):
    uv run python scripts/backfill.py RS --start 2024-01-01 --end 2024-01-31
"""

import argparse
from datetime import UTC, date, datetime

from forecasting.config import get_settings
from forecasting.ingestion.pipeline import backfill


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("country", nargs="?", default=get_settings().default_country)
    parser.add_argument("--start", type=date.fromisoformat, required=True)
    parser.add_argument("--end", type=date.fromisoformat, required=True)
    args = parser.parse_args()
    backfill(args.country, args.start, args.end, datetime.now(UTC))


if __name__ == "__main__":
    main()
