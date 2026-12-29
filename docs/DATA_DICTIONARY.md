# Data dictionary

Planned tables. None exist yet; raw and ML tables are created in phase 2, dbt models in phase 3.

All timestamps are UTC and mark the start of the interval. Load is in megawatts (MW).

## Raw tables

Written by Python.

### `raw.load_actual` and `raw.load_forecast`

| Column | Type | Description |
| --- | --- | --- |
| `country` | text, key | Country code, such as `RS` |
| `ts_utc` | timestamptz, key | Interval start, at the published resolution |
| `load_mw` / `forecast_mw` | double | Actual load / official day-ahead forecast |
| `retrieved_at` | timestamptz | When the value was fetched |

### `raw.weather`

| Column | Type | Description |
| --- | --- | --- |
| `country`, `city` | text, key | Configured location |
| `ts_utc` | timestamptz, key | Hour the forecast is valid for |
| `lead_days` | smallint, key | Days between prediction and valid time; the model uses 2 |
| `temperature` | double | °C at 2 m |
| `wind_speed` | double | km/h at 10 m |
| `cloud_cover` | double | Percent |
| `retrieved_at` | timestamptz | When the value was fetched |

## ML tables

### `ml.predictions`

| Column | Type | Description |
| --- | --- | --- |
| `country`, `ts_utc` | key | Forecast hour |
| `issue_date` | date, key | Local date the forecast was issued |
| `predicted_mw` | double | Forecast load |
| `model_version` | text | MLflow model version |
| `issued_at` | timestamptz | Exact creation time |
| `is_backfill` | boolean | True if created after the target day began |

### `ml.daily_metrics`

| Column | Type | Description |
| --- | --- | --- |
| `country`, `target_date` | key | Local day scored |
| `source` | text, key | `model`, `official` or `seasonal_naive` |
| `mae` | double | Mean absolute error, MW |
| `mape` | double | Mean absolute percentage error, percent |
| `hours_scored` | smallint | Hours with an actual value |

## dbt models

| Model | One row per | Contents |
| --- | --- | --- |
| `stg_load`, `stg_load_forecast` | country, interval | Typed values without duplicates |
| `stg_weather` | country, city, hour | Lead time of two days |
| `int_load_hourly` | country, hour | Hourly mean load and `is_missing` |
| `fct_features` | country, hour | Features and `load_mw`, empty for future hours |
| `fct_forecast_accuracy` | country, hour | Actual, both forecasts and both errors |
