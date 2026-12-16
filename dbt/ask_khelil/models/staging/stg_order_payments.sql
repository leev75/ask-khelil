select distinct
    order_id,
    cast(payment_sequential as integer)         as payment_seq,
    lower(trim(payment_type))                   as payment_type,
    cast(payment_installments as integer)       as installments,
    cast(payment_value as decimal(12, 2))       as payment_brl
from {{ source('raw', 'order_payments') }}
