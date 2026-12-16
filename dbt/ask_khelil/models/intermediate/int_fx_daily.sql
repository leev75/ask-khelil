-- One rate for every calendar day. Weekends and holidays have no rate in the API,
-- so they take the last known rate (usually Friday's).
with days as (
    select cast(d as date) as rate_date
    from generate_series(
        (select min(rate_date) from {{ ref('stg_fx_rates') }}),
        (select max(cast(ordered_at as date)) from {{ ref('stg_orders') }}),
        interval 1 day
    ) as t(d)
)

select
    days.rate_date,
    last_value(fx.brl_to_usd ignore nulls) over (
        order by days.rate_date rows between unbounded preceding and current row
    ) as brl_to_usd,
    fx.rate_date is null as is_filled
from days
left join {{ ref('stg_fx_rates') }} as fx using (rate_date)
