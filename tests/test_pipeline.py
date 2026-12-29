from datetime import UTC, date, datetime

from forecasting.ingestion import pipeline


def test_ingest_range_fetches_and_loads_each_source(monkeypatch):
    calls = []

    monkeypatch.setattr(pipeline.db, "apply_schema", lambda: calls.append("apply_schema"))
    monkeypatch.setattr(pipeline.storage, "ensure_bucket", lambda: calls.append("ensure_bucket"))
    monkeypatch.setattr(
        pipeline.entsoe,
        "fetch_load",
        lambda country, start, end, retrieved_at: calls.append(("fetch_load", country)),
    )
    monkeypatch.setattr(
        pipeline.entsoe,
        "fetch_load_forecast",
        lambda country, start, end, retrieved_at: calls.append(("fetch_load_forecast", country)),
    )
    monkeypatch.setattr(
        pipeline.weather,
        "fetch_weather",
        lambda country, start, end, retrieved_at: calls.append(("fetch_weather", country)),
    )
    monkeypatch.setattr(
        pipeline.loader,
        "load_latest",
        lambda prefix, dataset: calls.append(("load_latest", prefix, dataset)),
    )

    retrieved_at = datetime(2024, 1, 3, tzinfo=UTC)
    pipeline.ingest_range("RS", date(2024, 1, 1), date(2024, 1, 2), retrieved_at)

    assert ("fetch_load", "RS") in calls
    assert ("fetch_load_forecast", "RS") in calls
    assert ("fetch_weather", "RS") in calls
    assert ("load_latest", "raw/load_actual/RS", "load_actual") in calls
    assert ("load_latest", "raw/load_forecast/RS", "load_forecast") in calls
    assert ("load_latest", "raw/weather/RS/Belgrade", "weather") in calls


def test_ingest_daily_uses_the_recheck_window(monkeypatch):
    captured = {}

    def fake_ingest_range(country, start, end, retrieved_at):
        captured["country"] = country
        captured["start"] = start
        captured["end"] = end

    monkeypatch.setattr(pipeline, "ingest_range", fake_ingest_range)

    now = datetime(2024, 1, 10, 8, tzinfo=UTC)
    pipeline.ingest_daily("RS", now)

    assert captured["country"] == "RS"
    assert captured["start"] == date(2024, 1, 3)
    assert captured["end"] == date(2024, 1, 11)
