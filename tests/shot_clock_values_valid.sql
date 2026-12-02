-- Fail when populated shot-clock values fall outside a regulation period.
select *
from {{ ref('stg_yds_data') }}
where remaining_min < 0
   or remaining_min > 11
   or remaining_sec < 0
   or remaining_sec > 59
