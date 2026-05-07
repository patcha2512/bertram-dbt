{{ config(materialized='view') }}

select *
from raw.stg_bertram_customer