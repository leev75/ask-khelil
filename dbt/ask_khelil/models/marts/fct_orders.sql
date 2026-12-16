select
    o.order_id,
    co.customer_key,
    cast(o.ordered_at as date)                  as order_date,
    o.ordered_at,
    o.status,
    r.items_count,
    r.sellers_count,
    r.items_brl,
    r.freight_brl,
    r.revenue_brl,
    r.revenue_usd,
    r.brl_to_usd,
    r.payment_brl,
    r.main_payment_type,
    r.installments,
    d.delivered_at,
    d.estimated_delivery_date,
    d.delivery_days,
    d.is_late,
    d.days_late,
    rv.review_score,
    rv.has_comment,
    co.customer_order_number,
    co.customer_order_number = 1                as is_first_order
from {{ ref('stg_orders') }} as o
join {{ ref('int_customer_orders') }} as co using (order_id)
join {{ ref('int_order_revenue') }} as r using (order_id)
join {{ ref('int_order_delivery') }} as d using (order_id)
left join {{ ref('int_order_reviews') }} as rv using (order_id)
