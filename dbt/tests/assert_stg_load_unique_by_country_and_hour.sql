-- A dbt test fails if this query returns any rows.
select country, ts_utc, count(*)
from {{ ref('stg_load') }}
group by country, ts_utc
having count(*) > 1
