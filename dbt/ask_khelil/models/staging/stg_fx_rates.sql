select
    rate_date,
    base_currency,
    quote_currency,
    rate                                            as brl_to_usd
from {{ source('raw', 'fx_rates') }}
