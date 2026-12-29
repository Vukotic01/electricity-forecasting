-- One row per country, interval. Benchmark only (AGENTS.md: "never a feature").
select distinct on (country, ts_utc)
    country,
    ts_utc,
    forecast_mw::double precision as forecast_mw
from {{ source('raw', 'load_forecast') }}
order by country, ts_utc, retrieved_at desc
