-- Revenue per order = item prices + freight, in BRL and in USD at that day's rate.
with items as (
    select
        order_id,
        count(*)                        as items_count,
        count(distinct seller_id)       as sellers_count,
        sum(price_brl)                  as items_brl,
        sum(freight_brl)                as freight_brl
    from {{ ref('stg_order_items') }}
    group by 1
),

payments as (
    select
        order_id,
        sum(payment_brl)                                    as payment_brl,
        arg_max(payment_type, payment_brl)                  as main_payment_type,
        max(installments)                                   as installments
    from {{ ref('stg_order_payments') }}
    group by 1
)

select
    o.order_id,
    coalesce(i.items_count, 0)                              as items_count,
    coalesce(i.sellers_count, 0)                            as sellers_count,
    coalesce(i.items_brl, 0)                                as items_brl,
    coalesce(i.freight_brl, 0)                              as freight_brl,
    coalesce(i.items_brl, 0) + coalesce(i.freight_brl, 0)   as revenue_brl,
    fx.brl_to_usd,
    round((coalesce(i.items_brl, 0) + coalesce(i.freight_brl, 0)) * fx.brl_to_usd, 2) as revenue_usd,
    p.payment_brl,
    p.main_payment_type,
    p.installments
from {{ ref('stg_orders') }} as o
left join items as i using (order_id)
left join payments as p using (order_id)
left join {{ ref('int_fx_daily') }} as fx
    on fx.rate_date = cast(o.ordered_at as date)
