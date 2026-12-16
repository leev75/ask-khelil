select
    i.order_id || '-' || i.item_seq                     as order_item_key,
    i.order_id,
    i.item_seq,
    i.product_id                                        as product_key,
    i.seller_id                                         as seller_key,
    co.customer_key,
    cast(o.ordered_at as date)                          as order_date,
    o.status,
    i.price_brl,
    i.freight_brl,
    i.price_brl + i.freight_brl                         as revenue_brl,
    round((i.price_brl + i.freight_brl) * fx.brl_to_usd, 2) as revenue_usd
from {{ ref('stg_order_items') }} as i
join {{ ref('stg_orders') }} as o using (order_id)
join {{ ref('int_customer_orders') }} as co using (order_id)
left join {{ ref('int_fx_daily') }} as fx
    on fx.rate_date = cast(o.ordered_at as date)
