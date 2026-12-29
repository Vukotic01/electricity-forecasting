from datetime import UTC, datetime

import pyarrow as pa
import pytest
from moto import mock_aws

from forecasting import db
from forecasting.config import Settings
from forecasting.ingestion import loader, storage


@pytest.fixture(autouse=True)
def _mock_s3_settings(monkeypatch):
    settings = Settings(
        _env_file=None,
        aws_access_key_id="testing",
        aws_secret_access_key="testing",
        s3_endpoint_url=None,
        s3_bucket="electricity-forecasting-test",
    )
    monkeypatch.setattr(storage, "get_settings", lambda: settings)


@pytest.fixture(autouse=True)
def _clean_tables():
    db.apply_schema()
    with db.connection() as conn, conn.cursor() as cur:
        cur.execute("DELETE FROM raw.load_actual WHERE country = 'ZZ'")
    yield
    with db.connection() as conn, conn.cursor() as cur:
        cur.execute("DELETE FROM raw.load_actual WHERE country = 'ZZ'")


def _row_count(country: str) -> int:
    with db.connection() as conn, conn.cursor() as cur:
        cur.execute("SELECT COUNT(*) FROM raw.load_actual WHERE country = %s", (country,))
        return cur.fetchone()[0]


@mock_aws
def test_loading_the_same_file_twice_does_not_change_the_row_count():
    storage.ensure_bucket()
    table = pa.table(
        {
            "country": ["ZZ", "ZZ"],
            "ts_utc": [datetime(2024, 1, 1, 0, tzinfo=UTC), datetime(2024, 1, 1, 1, tzinfo=UTC)],
            "load_mw": [100.0, 110.0],
            "retrieved_at": [datetime(2024, 1, 2, tzinfo=UTC)] * 2,
        }
    )
    key = storage.write_raw("raw/load_actual/ZZ", table, datetime(2024, 1, 2, tzinfo=UTC))

    first_count = loader.load_file("load_actual", key)
    assert _row_count("ZZ") == 2
    assert first_count == 2

    second_count = loader.load_file("load_actual", key)
    assert _row_count("ZZ") == 2
    assert second_count == 2


@mock_aws
def test_reloading_updates_changed_values():
    storage.ensure_bucket()
    table = pa.table(
        {
            "country": ["ZZ"],
            "ts_utc": [datetime(2024, 1, 1, tzinfo=UTC)],
            "load_mw": [100.0],
            "retrieved_at": [datetime(2024, 1, 2, tzinfo=UTC)],
        }
    )
    key = storage.write_raw("raw/load_actual/ZZ", table, datetime(2024, 1, 2, tzinfo=UTC))
    loader.load_file("load_actual", key)

    corrected = pa.table(
        {
            "country": ["ZZ"],
            "ts_utc": [datetime(2024, 1, 1, tzinfo=UTC)],
            "load_mw": [125.0],
            "retrieved_at": [datetime(2024, 1, 3, tzinfo=UTC)],
        }
    )
    retrieved_at = datetime(2024, 1, 3, tzinfo=UTC)
    corrected_key = storage.write_raw("raw/load_actual/ZZ", corrected, retrieved_at)
    loader.load_file("load_actual", corrected_key)

    with db.connection() as conn, conn.cursor() as cur:
        cur.execute("SELECT load_mw FROM raw.load_actual WHERE country = 'ZZ'")
        assert cur.fetchone()[0] == 125.0
    assert _row_count("ZZ") == 1


@mock_aws
def test_load_latest_picks_the_newest_file():
    storage.ensure_bucket()
    older = pa.table(
        {
            "country": ["ZZ"],
            "ts_utc": [datetime(2024, 1, 1, tzinfo=UTC)],
            "load_mw": [100.0],
            "retrieved_at": [datetime(2024, 1, 1, tzinfo=UTC)],
        }
    )
    newer = pa.table(
        {
            "country": ["ZZ"],
            "ts_utc": [datetime(2024, 1, 2, tzinfo=UTC)],
            "load_mw": [200.0],
            "retrieved_at": [datetime(2024, 1, 2, tzinfo=UTC)],
        }
    )
    storage.write_raw("raw/load_actual/ZZ", older, datetime(2024, 1, 1, tzinfo=UTC))
    storage.write_raw("raw/load_actual/ZZ", newer, datetime(2024, 1, 2, tzinfo=UTC))

    count = loader.load_latest("raw/load_actual/ZZ", "load_actual")

    assert count == 1
    assert _row_count("ZZ") == 1


@mock_aws
def test_load_latest_returns_zero_when_nothing_written():
    storage.ensure_bucket()

    assert loader.load_latest("raw/load_actual/ZZ", "load_actual") == 0
