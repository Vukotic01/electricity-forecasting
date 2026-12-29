-- One row per country, interval. raw.load_actual's primary key already prevents
-- duplicates; dedup here is a defensive no-op, verified by the unique test below.
select distinct on (country, ts_utc)
    country,
    ts_utc,
    load_mw::double precision as load_mw
from {{ source('raw', 'load_actual') }}
order by country, ts_utc, retrieved_at desc
