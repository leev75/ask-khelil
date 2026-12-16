-- The raw file has many points per zip prefix; keep one average point per prefix.
select
    geolocation_zip_code_prefix                         as zip_code_prefix,
    avg(cast(geolocation_lat as double))                as latitude,
    avg(cast(geolocation_lng as double))                as longitude
from {{ source('raw', 'geolocation') }}
group by 1
