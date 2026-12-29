-- One row per country, city, hour. lead_days = 2 keeps only the forecast made 48
-- hours before its valid time (AGENTS.md: "Weather comes from _previous_day2 in
-- both training and prediction").
select distinct on (country, city, ts_utc)
    country,
    city,
    ts_utc,
    temperature::double precision as temperature,
    wind_speed::double precision as wind_speed,
    cloud_cover::double precision as cloud_cover
from {{ source('raw', 'weather') }}
where lead_days = 2
order by country, city, ts_utc, retrieved_at desc
