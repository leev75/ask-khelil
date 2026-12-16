select
    product_id                              as product_key,
    category,
    category_pt,
    photos_qty,
    weight_g,
    length_cm,
    height_cm,
    width_cm
from {{ ref('stg_products') }}
