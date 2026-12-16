-- Numbers each real customer's orders (1st, 2nd, ...) using customer_unique_id,
-- because Olist gives a new customer_id to every order.
select
    o.order_id,
    c.customer_unique_id                                as customer_key,
    c.city,
    c.state,
    c.zip_code_prefix,
    row_number() over (
        partition by c.customer_unique_id order by o.ordered_at, o.order_id
    )                                                   as customer_order_number
from {{ ref('stg_orders') }} as o
join {{ ref('stg_customers') }} as c using (customer_id)
