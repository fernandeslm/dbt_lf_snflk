-- Fail when populated shot context values fall outside their expected ranges.
select *
from {{ ref('stg_yds_data') }}
where power_of_shot < 1
   or power_of_shot > 7
   or knockout_match not in (0, 1)
