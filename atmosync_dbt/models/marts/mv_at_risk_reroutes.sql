{% if target.type == 'snowflake' %}
  {{ config(materialized='materialized_view', cluster_by=['CONTAINER_ID']) }}
{% else %}
  {{ config(materialized='materialized_view') }}
{% endif %}

select
    CONTAINER_ID,
    COMMODITY,
    ORIGIN,
    DESTINATION,
    ROUTE,
    STATUS,
    IS_AT_RISK,
    LAST_RECORDED_AT,
    TEMPERATURE,
    HUMIDITY,
    VIBRATION,
    TIME_TO_SPOILAGE_HOURS,
    HOURS_TO_DESTINATION,
    DESTINATION_IS_REACHABLE,
    RECOMMENDED_MARKET,
    DISTANCE_TO_RECOMMENDED_MARKET_KM,
    HOURS_TO_RECOMMENDED_MARKET,
    ARBITRAGE_MARGIN_PER_KG,
    MARGIN_GAIN_PER_KG,
    RECOMMENDED_ACTION,
    CURRENCY

from {{ ref('mart_spoilage_arbitrage') }}
where STATUS = 'RISK'
  and RECOMMENDED_MARKET is not null
