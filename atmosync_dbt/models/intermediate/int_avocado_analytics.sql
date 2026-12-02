
{% if target.type == 'snowflake' %}
  {{ config(materialized='table', cluster_by=['CONTAINER_ID', 'RECORDED_AT']) }}
{% else %}
  {{ config(materialized='table') }}
{% endif %}

WITH iot AS (

    SELECT *
    FROM {{ ref('stg_avocado_iot') }}

),

pricing AS (

    SELECT *
    FROM {{ ref('avocado_pricing') }}

),

joined_data AS (

    SELECT
        i.CONTAINER_ID,
        i.COMMODITY,
        i.TEMPERATURE,
        i.HUMIDITY,
        i.VIBRATION,
        i.STATUS,
        i.RECORDED_AT,
        i.ORIGIN,
        i.DESTINATION,
        i.TRANSPORT_STATUS,

        p.MARKET,
        p.PRICE_PER_KG,
        p.CURRENCY,
        p.RECORDED_DATE AS PRICE_DATE

    FROM iot i

    LEFT JOIN pricing p
        ON UPPER(TRIM(i.COMMODITY)) =
           UPPER(TRIM(p.COMMODITY))

        AND UPPER(TRIM(i.ORIGIN)) =
            UPPER(TRIM(p.MARKET))

        AND p.RECORDED_DATE <= {{ to_date('i.RECORDED_AT') }}

),

ranked as (

    SELECT
        *,
        ROW_NUMBER() OVER (
            PARTITION BY CONTAINER_ID, RECORDED_AT
            ORDER BY PRICE_DATE DESC NULLS LAST
        ) AS _price_rank

    FROM joined_data

)

SELECT
    CONTAINER_ID,
    COMMODITY,
    TEMPERATURE,
    HUMIDITY,
    VIBRATION,
    STATUS,
    RECORDED_AT,
    ORIGIN,
    DESTINATION,
    TRANSPORT_STATUS,
    MARKET,
    PRICE_PER_KG,
    CURRENCY,
    PRICE_DATE

FROM ranked
WHERE _price_rank = 1
