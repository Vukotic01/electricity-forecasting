select country, ts_utc, count(*)
from {{ ref('fct_features') }}
group by country, ts_utc
having count(*) > 1
