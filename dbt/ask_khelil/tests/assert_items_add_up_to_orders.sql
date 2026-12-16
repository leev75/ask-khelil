-- Total revenue must be the same whether summed by order or by order line.
select
    (select sum(revenue_brl) from {{ ref('fct_orders') }})       as orders_total,
    (select sum(revenue_brl) from {{ ref('fct_order_items') }})  as items_total
where orders_total <> items_total
