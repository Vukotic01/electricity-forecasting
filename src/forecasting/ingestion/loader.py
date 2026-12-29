"""Idempotent upsert of raw Parquet files into Postgres (docs/DATA_DICTIONARY.md).

Every raw table's primary key matches its natural key, so loading the same file
twice upserts the same rows instead of duplicating them (data rule: "Postgres
keeps the latest value for each key").
"""

import pandas as pd
from psycopg import sql

from forecasting import db
from forecasting.ingestion import storage

TABLES = {
    "load_actual": ("raw", "load_actual", ["country", "ts_utc"]),
    "load_forecast": ("raw", "load_forecast", ["country", "ts_utc"]),
    "weather": ("raw", "weather", ["country", "city", "ts_utc", "lead_days"]),
}


def _rows(frame: pd.DataFrame) -> list[tuple]:
    clean = frame.where(pd.notna(frame), None)
    return [
        tuple(value.item() if hasattr(value, "item") else value for value in row)
        for row in clean.itertuples(index=False, name=None)
    ]


def _upsert(dataset: str, frame: pd.DataFrame) -> int:
    schema, table, keys = TABLES[dataset]
    columns = list(frame.columns)
    update_columns = [column for column in columns if column not in keys]

    statement = sql.SQL(
        "INSERT INTO {table} ({columns}) VALUES ({placeholders}) "
        "ON CONFLICT ({keys}) DO UPDATE SET {updates}"
    ).format(
        table=sql.Identifier(schema, table),
        columns=sql.SQL(", ").join(map(sql.Identifier, columns)),
        placeholders=sql.SQL(", ").join(sql.Placeholder() for _ in columns),
        keys=sql.SQL(", ").join(map(sql.Identifier, keys)),
        updates=sql.SQL(", ").join(
            sql.SQL("{0} = EXCLUDED.{0}").format(sql.Identifier(column))
            for column in update_columns
        ),
    )

    rows = _rows(frame)
    with db.connection() as conn, conn.cursor() as cur:
        cur.executemany(statement, rows)
    return len(rows)


def load_file(dataset: str, key: str) -> int:
    """Upsert one raw Parquet file's rows into Postgres. Rerunning it adds no rows."""
    frame = storage.read_raw(key).to_pandas()
    return _upsert(dataset, frame)


def load_latest(prefix: str, dataset: str) -> int:
    """Upsert the newest raw file under `prefix`. Zero rows if nothing has been written yet."""
    keys = storage.list_keys(prefix)
    if not keys:
        return 0
    return load_file(dataset, keys[-1])
