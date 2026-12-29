from forecasting import db


def test_apply_schema_creates_raw_and_ml_tables():
    db.apply_schema()

    with db.connection() as conn, conn.cursor() as cur:
        cur.execute(
            "select table_schema, table_name from information_schema.tables "
            "where table_schema in ('raw', 'ml') order by table_schema, table_name"
        )
        tables = cur.fetchall()

    assert ("ml", "daily_metrics") in tables
    assert ("ml", "predictions") in tables
    assert ("raw", "load_actual") in tables
    assert ("raw", "load_forecast") in tables
    assert ("raw", "weather") in tables


def test_apply_schema_is_idempotent():
    db.apply_schema()
    db.apply_schema()
