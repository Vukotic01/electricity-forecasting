-- One row per country, hour: the mean load within the hour, and whether it has
-- no value at all (AGENTS.md: "An hour is marked is_missing if it has no value
-- at all"). The spine always reaches 3 days past now(), so fct_features can
-- include tomorrow's rows even before any load exists for them.
with bounds as (
    select
        country,
        date_trunc('hour', min(ts_utc)) as min_ts_utc,
        greatest(date_trunc('hour', max(ts_utc)), date_trunc('hour', now()))
            + interval '3 days' as max_ts_utc
    from {{ ref('stg_load') }}
    group by country
),

hours as (
    select
        bounds.country,
        generate_series(bounds.min_ts_utc, bounds.max_ts_utc, interval '1 hour') as ts_utc
    from bounds
),

hourly_mean as (
    select
        country,
        date_trunc('hour', ts_utc) as ts_utc,
        avg(load_mw) as load_mw,
        count(load_mw) as value_count
    from {{ ref('stg_load') }}
    group by country, date_trunc('hour', ts_utc)
)

select
    hours.country,
    hours.ts_utc,
    hourly_mean.load_mw,
    coalesce(hourly_mean.value_count, 0) = 0 as is_missing
from hours
left join hourly_mean
    on hours.country = hourly_mean.country
    and hours.ts_utc = hourly_mean.ts_utc
