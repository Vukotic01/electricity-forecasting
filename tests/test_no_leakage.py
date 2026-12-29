"""Guards the leakage rules in AGENTS.md: no demand lag shorter than 48 hours, the
official forecast is never a feature, and weather is always the 48-hour-ahead
forecast. These check the compiled SQL text rather than a live warehouse, since
dbt build (phase 3's real test) runs against whatever data has actually been loaded.
"""

import re
from pathlib import Path

DBT_MODELS = Path(__file__).resolve().parents[1] / "dbt" / "models"


def _read(*parts: str) -> str:
    return DBT_MODELS.joinpath(*parts).read_text()


def test_fct_features_never_references_the_official_forecast():
    sql = _read("marts", "fct_features.sql")
    assert "stg_load_forecast" not in sql
    assert "forecast_mw" not in sql


def test_fct_features_lags_are_at_least_48_hours():
    sql = _read("marts", "fct_features.sql")
    offsets = [int(offset) for offset in re.findall(r"lag\(load_mw,\s*(\d+)\)", sql)]
    assert offsets == [48, 168]


def test_stg_weather_filters_to_the_48_hour_ahead_forecast():
    sql = _read("staging", "stg_weather.sql")
    assert "lead_days = 2" in sql
