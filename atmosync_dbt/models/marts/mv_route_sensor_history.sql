{% if target.type == 'snowflake' %}
  {{ config(materialized='materialized_view', cluster_by=['RECORDED_AT', 'CONTAINER_ID']) }}
{% else %}
  {{ config(materialized='materialized_view') }}
{% endif %}

select
    ROUTE_EVENT_ID,
    CONTAINER_ID,
    ORIGIN,
    DESTINATION,
    ROUTE,
    RECORDED_AT,
    TEMPERATURE,
    HUMIDITY,
    VIBRATION,
    STATUS,
    TRANSPORT_STATUS

from {{ ref('mart_route_history') }}
