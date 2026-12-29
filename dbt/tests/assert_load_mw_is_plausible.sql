-- Sanity bound, not a tight calibration: national demand should never be
-- negative or absurdly large regardless of which country is configured.
select *
from {{ ref('stg_load') }}
where load_mw is not null
    and (load_mw < 0 or load_mw > 50000)
