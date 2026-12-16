-- Two Portuguese categories are missing from Olist's translation file, so they are
-- translated here. Products with no category get 'unknown'.
with translations as (
    select product_category_name, product_category_name_english
    from {{ source('raw', 'product_category_name_translation') }}
    union all
    select * from (values
        ('pc_gamer', 'pc_gamer'),
        ('portateis_cozinha_e_preparadores_de_alimentos', 'portable_kitchen_and_food_preparers')
    ) as extra(product_category_name, product_category_name_english)
)

select distinct
    p.product_id,
    coalesce(p.product_category_name, 'unknown')                    as category_pt,
    coalesce(t.product_category_name_english, 'unknown')            as category,
    cast(p.product_photos_qty as integer)                           as photos_qty,
    cast(p.product_weight_g as integer)                             as weight_g,
    cast(p.product_length_cm as integer)                            as length_cm,
    cast(p.product_height_cm as integer)                            as height_cm,
    cast(p.product_width_cm as integer)                             as width_cm
from {{ source('raw', 'products') }} as p
left join translations as t
    on p.product_category_name = t.product_category_name
