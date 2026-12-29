-- Sanity bound for the region; catches unit errors (e.g. Kelvin) more than
-- genuine weather extremes.
select *
from {{ ref('stg_weather') }}
where temperature is not null
    and (temperature < -30 or temperature > 50)
