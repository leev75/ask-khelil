-- Some orders have more than one review; keep the most recent one.
select
    order_id,
    review_score,
    comment_message is not null         as has_comment
from {{ ref('stg_order_reviews') }}
qualify row_number() over (
    partition by order_id order by answered_at desc nulls last, created_at desc, review_id
) = 1
