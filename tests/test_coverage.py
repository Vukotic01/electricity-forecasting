import json
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pandas as pd

from forecasting.coverage import _hourly_present, missing_hours, parse_weather_hours

FIXTURES = Path(__file__).parent / "fixtures"


def test_missing_hours_returns_gaps_in_order():
    start = datetime(2024, 1, 1, tzinfo=UTC)
    expected = [start + timedelta(hours=i) for i in range(5)]
    present = [expected[0], expected[2], expected[4]]

    assert missing_hours(expected, present) == [expected[1], expected[3]]


def test_missing_hours_empty_when_all_present():
    start = datetime(2024, 1, 1, tzinfo=UTC)
    expected = [start + timedelta(hours=i) for i in range(3)]

    assert missing_hours(expected, expected) == []


def test_hourly_present_skips_nan_hours():
    index = pd.date_range("2024-01-01", periods=4, freq="1h", tz="UTC")
    series = pd.Series([1.0, float("nan"), 3.0, 4.0], index=index)

    present = _hourly_present(series)

    assert present == [index[0].to_pydatetime(), index[2].to_pydatetime(), index[3].to_pydatetime()]


def test_parse_weather_hours_skips_null_values():
    payload = json.loads((FIXTURES / "open_meteo_sample.json").read_text())

    hours = parse_weather_hours(payload)

    assert hours == [
        datetime(2024, 6, 1, 0, tzinfo=UTC),
        datetime(2024, 6, 1, 1, tzinfo=UTC),
        datetime(2024, 6, 1, 3, tzinfo=UTC),
    ]
