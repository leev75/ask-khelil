-- Every day with orders must have an exchange rate, or USD revenue would be missing.
select distinct o.order_date
from {{ ref('fct_orders') }} as o
left join {{ ref('int_fx_daily') }} as fx on fx.rate_date = o.order_date
where fx.brl_to_usd is null
