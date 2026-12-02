{% if target.type == 'snowflake' %}
  {{ config(
      materialized='incremental',
      unique_key='ROUTE_EVENT_ID',
      incremental_strategy='merge',
      cluster_by=['RECORDED_AT', 'CONTAINER_ID']
  ) }}
{% else %}
  {{ config(
      materialized='incremental',
      unique_key='ROUTE_EVENT_ID',
      incremental_strategy='delete+insert'
  ) }}
{% endif %}

with events as (

    select
        CONTAINER_ID || '|' || cast(RECORDED_AT as varchar) as ROUTE_EVENT_ID,
        CONTAINER_ID,
        COMMODITY,
        ORIGIN,
        DESTINATION,
        ORIGIN || ' -> ' || DESTINATION as ROUTE,
        RECORDED_AT,
        TEMPERATURE,
        HUMIDITY,
        VIBRATION,
        coalesce(STATUS, 'UNKNOWN') as STATUS,
        TRANSPORT_STATUS,
        MARKET,
        PRICE_PER_KG,
        CURRENCY,
        PRICE_DATE

    from {{ ref('int_avocado_analytics') }}

)

select *
from events

{% if is_incremental() %}
where RECORDED_AT >= (
    select coalesce(
        max(RECORDED_AT),
        cast('1900-01-01 00:00:00' as timestamp)
    )
    from {{ this }}
)
{% endif %}
