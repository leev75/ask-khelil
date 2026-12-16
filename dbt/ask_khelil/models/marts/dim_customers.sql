-- One row per real customer. Location = where their latest order was sent.
with per_customer as (
    select
        co.customer_key,
        arg_max(co.city, co.customer_order_number)              as city,
        arg_max(co.state, co.customer_order_number)             as state,
        arg_max(co.zip_code_prefix, co.customer_order_number)   as zip_code_prefix,
        min(cast(o.ordered_at as date))                         as first_order_date,
        max(cast(o.ordered_at as date))                         as last_order_date,
        count(*)                                                as total_orders
    from {{ ref('int_customer_orders') }} as co
    join {{ ref('stg_orders') }} as o using (order_id)
    group by 1
)

select
    c.customer_key,
    c.city,
    c.state,
    g.latitude,
    g.longitude,
    c.first_order_date,
    c.last_order_date,
    c.total_orders,
    c.total_orders > 1                                          as is_repeat
from per_customer as c
left join {{ ref('stg_geolocation') }} as g using (zip_code_prefix)
