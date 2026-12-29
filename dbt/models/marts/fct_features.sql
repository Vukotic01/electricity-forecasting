-- One row per country, hour: the first-model feature set (docs/SPECIFICATION.md
-- section 8) plus load_mw, null for hours that have not happened yet. Candidate
-- features (load_avg_7d, wind_speed, cloud_cover, degree days, month, is_weekend,
-- is_day_before_holiday) are added in phase 4 once each is shown to help.
--
-- Leakage rules (AGENTS.md): lags are at least 48 hours, weather is the forecast
-- made 48 hours ahead (stg_weather already filters to lead_days = 2), and the
-- official forecast is never referenced here.
with local_time as (
    select
        int_load_hourly.country,
        int_load_hourly.ts_utc,
        int_load_hourly.load_mw,
        (int_load_hourly.ts_utc at time zone country_timezones.tz_name) as local_ts
    from {{ ref('int_load_hourly') }} as int_load_hourly
    inner join {{ ref('country_timezones') }} as country_timezones
        on int_load_hourly.country = country_timezones.country
),

lagged as (
    select
        country,
        ts_utc,
        load_mw,
        local_ts,
        lag(load_mw, 48) over (partition by country order by ts_utc) as load_lag_48h,
        lag(load_mw, 168) over (partition by country order by ts_utc) as load_lag_168h
    from local_time
)

select
    lagged.country,
    lagged.ts_utc,
    lagged.load_mw,
    lagged.load_lag_48h,
    lagged.load_lag_168h,
    int_weather_hourly.temperature,
    extract(hour from lagged.local_ts)::smallint as hour,
    extract(isodow from lagged.local_ts)::smallint as day_of_week,
    (holidays.date is not null) as is_holiday
from lagged
left join {{ ref('int_weather_hourly') }} as int_weather_hourly
    on lagged.country = int_weather_hourly.country
    and lagged.ts_utc = int_weather_hourly.ts_utc
left join {{ ref('holidays') }} as holidays
    on lagged.country = holidays.country
    and holidays.date = lagged.local_ts::date
