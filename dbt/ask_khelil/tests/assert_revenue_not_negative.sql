-- Revenue can never be below zero.
select order_id, revenue_brl
from {{ ref('fct_orders') }}
where revenue_brl < 0 or items_brl < 0 or freight_brl < 0
