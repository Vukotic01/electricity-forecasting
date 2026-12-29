from datetime import UTC, datetime

import pyarrow as pa
import pytest
from moto import mock_aws

from forecasting.config import Settings
from forecasting.ingestion import storage


@pytest.fixture(autouse=True)
def _mock_settings(monkeypatch):
    settings = Settings(
        _env_file=None,
        aws_access_key_id="testing",
        aws_secret_access_key="testing",
        s3_endpoint_url=None,
        s3_bucket="electricity-forecasting-test",
    )
    monkeypatch.setattr(storage, "get_settings", lambda: settings)


@mock_aws
def test_write_then_read_round_trip():
    storage.ensure_bucket()
    table = pa.table({"country": ["RS"], "load_mw": [1234.5]})

    key = storage.write_raw("raw/load_actual/RS", table, datetime(2024, 1, 1, tzinfo=UTC))

    assert storage.read_raw(key).to_pylist() == table.to_pylist()


@mock_aws
def test_write_never_overwrites_existing_keys():
    storage.ensure_bucket()

    first = storage.write_raw(
        "raw/load_actual/RS", pa.table({"a": [1]}), datetime(2024, 1, 1, tzinfo=UTC)
    )
    second = storage.write_raw(
        "raw/load_actual/RS", pa.table({"a": [2]}), datetime(2024, 1, 2, tzinfo=UTC)
    )

    assert first != second
    assert storage.list_keys("raw/load_actual/RS") == sorted([first, second])
    assert storage.read_raw(first).to_pylist() == [{"a": 1}]
    assert storage.read_raw(second).to_pylist() == [{"a": 2}]


@mock_aws
def test_ensure_bucket_is_idempotent():
    storage.ensure_bucket()
    storage.ensure_bucket()
