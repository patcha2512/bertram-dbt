-- mart_bertram_item.sql
{{ config(
    materialized='table',
    as_columnstore=false
) }}

select top 10 
    [No_]         as item_code,
    [Description] as item_name,
    count(*)      as cnt,
    getdate()     as updated_at

from {{ ref('stg_bertram_item') }}

where [No_] like 'SP%'

group by 
    [No_],
    [Description]