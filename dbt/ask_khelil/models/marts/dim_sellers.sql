with sales as (
    select
        i.seller_id,
        min(cast(o.ordered_at as date))     as first_sale_date,
        max(cast(o.ordered_at as date))     as last_sale_date,
        count(*)                            as items_sold
    from {{ ref('stg_order_items') }} as i
    join {{ ref('stg_orders') }} as o using (order_id)
    group by 1
)

select
    s.seller_id                             as seller_key,
    s.city,
    s.state,
    g.latitude,
    g.longitude,
    sales.first_sale_date,
    sales.last_sale_date,
    coalesce(sales.items_sold, 0)           as items_sold
from {{ ref('stg_sellers') }} as s
left join sales using (seller_id)
left join {{ ref('stg_geolocation') }} as g
    on g.zip_code_prefix = s.zip_code_prefix
