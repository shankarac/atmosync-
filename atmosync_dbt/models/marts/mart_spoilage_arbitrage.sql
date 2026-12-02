{% if target.type == 'snowflake' %}
  {{ config(materialized='table', cluster_by=['STATUS', 'CONTAINER_ID']) }}
{% else %}
  {{ config(materialized='table') }}
{% endif %}

with ranked as (

    select
        options.*,
        row_number() over (
            partition by CONTAINER_ID
            order by
                case when IS_REACHABLE then 0 else 1 end,
                ARBITRAGE_MARGIN_PER_KG desc,
                DISTANCE_KM asc,
                MARKET_NAME asc
        ) as _recommendation_rank

    from {{ ref('int_arbitrage_margin') }} as options

),

choice as (

    select *
    from ranked
    where _recommendation_rank = 1

),

destination as (

    select *
    from {{ ref('int_arbitrage_margin') }}
    where MARKET_KEY = upper(trim(DESTINATION))

)

select
    choice.CONTAINER_ID,
    choice.COMMODITY,
    choice.ORIGIN,
    choice.DESTINATION,
    choice.ROUTE,
    choice.STATUS,
    choice.STATUS = 'RISK' as IS_AT_RISK,
    choice.LAST_RECORDED_AT,
    choice.TEMPERATURE,
    choice.HUMIDITY,
    choice.VIBRATION,
    choice.BASE_SHELF_HOURS,
    choice.SHELF_HOURS_CONSUMED,
    choice.TIME_TO_SPOILAGE_HOURS,
    choice.ORIGIN_PRICE_PER_KG,
    destination.MARKET_PRICE_PER_KG as DESTINATION_PRICE_PER_KG,
    destination.DISTANCE_KM as DISTANCE_TO_DESTINATION_KM,
    destination.HOURS_TO_MARKET as HOURS_TO_DESTINATION,
    destination.ARBITRAGE_MARGIN_PER_KG as DESTINATION_MARGIN_PER_KG,
    destination.IS_REACHABLE as DESTINATION_IS_REACHABLE,
    case
        when choice.STATUS = 'RISK' then choice.MARKET_NAME
    end as RECOMMENDED_MARKET,
    case
        when choice.STATUS = 'RISK' then choice.DISTANCE_KM
    end as DISTANCE_TO_RECOMMENDED_MARKET_KM,
    case
        when choice.STATUS = 'RISK' then choice.HOURS_TO_MARKET
    end as HOURS_TO_RECOMMENDED_MARKET,
    case
        when choice.STATUS = 'RISK' then choice.MARKET_PRICE_PER_KG
    end as RECOMMENDED_PRICE_PER_KG,
    case
        when choice.STATUS = 'RISK' then choice.ARBITRAGE_MARGIN_PER_KG
    end as ARBITRAGE_MARGIN_PER_KG,
    case
        when choice.STATUS = 'RISK'
            then choice.ARBITRAGE_MARGIN_PER_KG - destination.ARBITRAGE_MARGIN_PER_KG
    end as MARGIN_GAIN_PER_KG,
    case
        when choice.STATUS <> 'RISK' then 'MONITOR'
        when choice.MARKET_KEY = upper(trim(choice.DESTINATION)) then 'KEEP'
        else 'REROUTE'
    end as RECOMMENDED_ACTION,
    choice.CURRENCY,
    choice.TRUCK_SPEED_KMH,
    choice.FREIGHT_INR_PER_KG_KM

from choice
inner join destination
    on choice.CONTAINER_ID = destination.CONTAINER_ID
