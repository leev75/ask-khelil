-- customer_id is new for every order; customer_unique_id is the real person.
select distinct
    customer_id,
    customer_unique_id,
    customer_zip_code_prefix                        as zip_code_prefix,
    lower(trim(customer_city))                      as city,
    upper(trim(customer_state))                     as state
from {{ source('raw', 'customers') }}
