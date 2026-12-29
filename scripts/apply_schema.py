"""Apply sql/*.sql to Postgres. Safe to run repeatedly (docs/ROADMAP.md phase 2).

uv run python scripts/apply_schema.py
"""

from forecasting.db import apply_schema

if __name__ == "__main__":
    apply_schema()
