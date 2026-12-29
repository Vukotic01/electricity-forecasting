select country, city, ts_utc, count(*)
from {{ ref('stg_weather') }}
group by country, city, ts_utc
having count(*) > 1
