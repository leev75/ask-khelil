select
    cast(d as date)                         as date,
    year(d)                                 as year,
    quarter(d)                              as quarter,
    month(d)                                as month,
    monthname(d)                            as month_name,
    strftime(d, '%Y-%m')                    as year_month,
    weekofyear(d)                           as week_of_year,
    isodow(d)                               as day_of_week,
    dayname(d)                              as day_name,
    isodow(d) in (6, 7)                     as is_weekend
from generate_series(date '2016-01-01', date '2018-12-31', interval 1 day) as t(d)
