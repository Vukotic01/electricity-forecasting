select country, ts_utc, count(*)
from {{ ref('stg_load_forecast') }}
group by country, ts_utc
having count(*) > 1
