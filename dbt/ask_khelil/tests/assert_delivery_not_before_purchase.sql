-- An order cannot reach the customer before it was bought.
select order_id, ordered_at, delivered_at
from {{ ref('fct_orders') }}
where delivered_at < ordered_at
