-- One row per country, hour: each city's weather averaged, weighted by population
-- (docs/SPECIFICATION.md section 5). city_populations is seeded from the same
-- cities ingestion actually fetches (scripts/generate_city_population_seed.py).
with weighted as (
    select
        stg_weather.country,
        stg_weather.ts_utc,
        stg_weather.temperature * city_populations.population as weighted_temperature,
        stg_weather.wind_speed * city_populations.population as weighted_wind_speed,
        stg_weather.cloud_cover * city_populations.population as weighted_cloud_cover,
        city_populations.population
    from {{ ref('stg_weather') }} as stg_weather
    inner join {{ ref('city_populations') }} as city_populations
        on stg_weather.country = city_populations.country
        and stg_weather.city = city_populations.city
)

select
    country,
    ts_utc,
    sum(weighted_temperature) / nullif(sum(population), 0) as temperature,
    sum(weighted_wind_speed) / nullif(sum(population), 0) as wind_speed,
    sum(weighted_cloud_cover) / nullif(sum(population), 0) as cloud_cover
from weighted
group by country, ts_utc
