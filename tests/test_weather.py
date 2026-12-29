import json
import math
from datetime import UTC, datetime
from pathlib import Path

import pytest

from forecasting.ingestion.weather import to_table

FIXTURES = Path(__file__).parent / "fixtures"


def _payload() -> dict:
    body = json.loads((FIXTURES / "open_meteo_weather_sample.json").read_text())
    return body["hourly"]


def test_to_table_has_the_raw_weather_columns():
    table = to_table(_payload(), "RS", "Belgrade", datetime(2024, 6, 2, tzinfo=UTC))

    assert table.column_names == [
        "country",
        "city",
        "ts_utc",
        "temperature",
        "wind_speed",
        "cloud_cover",
        "lead_days",
        "retrieved_at",
    ]
    assert table.column("country").to_pylist() == ["RS"] * 3
    assert table.column("city").to_pylist() == ["Belgrade"] * 3
    assert table.column("lead_days").to_pylist() == [2, 2, 2]


def test_to_table_keeps_null_temperature_for_a_missing_hour():
    table = to_table(_payload(), "RS", "Belgrade", datetime(2024, 6, 2, tzinfo=UTC))

    temperatures = table.column("temperature").to_pylist()
    assert temperatures[:2] == [19.8, 19.2]
    assert temperatures[2] is None or math.isnan(temperatures[2])


def test_to_table_rejects_cloud_cover_outside_0_to_100():
    payload = _payload()
    payload["cloud_cover_previous_day2"] = [40, 55, 140]

    with pytest.raises(ValueError, match="cloud_cover"):
        to_table(payload, "RS", "Belgrade", datetime(2024, 6, 2, tzinfo=UTC))
