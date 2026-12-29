from datetime import UTC, datetime

import pandas as pd
import pytest

from forecasting.ingestion.entsoe import to_table


def _series(values: list[float]) -> pd.Series:
    index = pd.date_range("2024-01-01", periods=len(values), freq="1h", tz="Europe/Belgrade")
    return pd.Series(values, index=index)


def test_to_table_has_country_ts_utc_and_value_columns():
    retrieved_at = datetime(2024, 1, 2, tzinfo=UTC)

    table = to_table(_series([100.0, 150.0]), "RS", "load_mw", retrieved_at)

    assert table.column_names == ["country", "ts_utc", "load_mw", "retrieved_at"]
    assert table.column("country").to_pylist() == ["RS", "RS"]
    assert table.column("load_mw").to_pylist() == [100.0, 150.0]


def test_to_table_converts_local_index_to_utc():
    retrieved_at = datetime(2024, 1, 2, tzinfo=UTC)

    table = to_table(_series([100.0]), "RS", "load_mw", retrieved_at)

    # Belgrade is UTC+1 (CET) in January.
    assert table.column("ts_utc").to_pylist()[0] == datetime(2023, 12, 31, 23, tzinfo=UTC)


def test_to_table_rejects_negative_values():
    with pytest.raises(ValueError, match="negative"):
        to_table(_series([100.0, -5.0]), "RS", "load_mw", datetime(2024, 1, 2, tzinfo=UTC))
