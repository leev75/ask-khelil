-- A review id can appear on more than one order, and an order can have more than
-- one review, so a row is one (review, order) pair.
select distinct
    review_id || '-' || order_id                    as review_key,
    review_id,
    order_id,
    cast(review_score as integer)                   as review_score,
    nullif(trim(review_comment_title), '')          as comment_title,
    nullif(trim(review_comment_message), '')        as comment_message,
    cast(review_creation_date as timestamp)         as created_at,
    cast(review_answer_timestamp as timestamp)      as answered_at
from {{ source('raw', 'order_reviews') }}
