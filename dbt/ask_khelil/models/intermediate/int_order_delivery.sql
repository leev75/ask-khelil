-- Delivery time and lateness. Late = delivered on a later day than the estimate.
select
    order_id,
    delivered_at,
    estimated_delivery_date,
    round(date_diff('second', ordered_at, delivered_at) / 86400.0, 1)          as delivery_days,
    case
        when delivered_at is null then null
        else cast(delivered_at as date) > estimated_delivery_date
    end                                                                          as is_late,
    case
        when cast(delivered_at as date) > estimated_delivery_date
            then date_diff('day', estimated_delivery_date, cast(delivered_at as date))
        else 0
    end                                                                          as days_late
from {{ ref('stg_orders') }}
