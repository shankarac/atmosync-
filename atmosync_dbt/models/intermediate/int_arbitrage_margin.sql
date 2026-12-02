{{ config(materialized='table') }}

with assumptions as (

    select
        cast({{ var('truck_speed_kmh') }} as float) as TRUCK_SPEED_KMH,
        cast({{ var('freight_inr_per_kg_km') }} as float) as FREIGHT_INR_PER_KG_KM

),

latest_price as (

    select
        upper(trim(COMMODITY)) as COMMODITY_KEY,
        upper(trim(MARKET)) as MARKET_KEY,
        max(MARKET) as MARKET_NAME,
        max(CURRENCY) as CURRENCY,
        max(PRICE_PER_KG) as PRICE_PER_KG

    from {{ ref('avocado_pricing') }} as prices
    inner join (
        select
            upper(trim(COMMODITY)) as COMMODITY_KEY,
            upper(trim(MARKET)) as MARKET_KEY,
            max(RECORDED_DATE) as PRICE_DATE
        from {{ ref('avocado_pricing') }}
        group by 1, 2
    ) as newest
        on upper(trim(prices.COMMODITY)) = newest.COMMODITY_KEY
        and upper(trim(prices.MARKET)) = newest.MARKET_KEY
        and prices.RECORDED_DATE = newest.PRICE_DATE

    group by 1, 2

)

select
    clock.CONTAINER_ID,
    clock.COMMODITY,
    clock.ORIGIN,
    clock.DESTINATION,
    clock.ROUTE,
    clock.STATUS,
    clock.LAST_RECORDED_AT,
    clock.TEMPERATURE,
    clock.HUMIDITY,
    clock.VIBRATION,
    clock.BASE_SHELF_HOURS,
    clock.SHELF_HOURS_CONSUMED,
    clock.TIME_TO_SPOILAGE_HOURS,
    distance.MARKET_KEY,
    distance.MARKET_NAME,
    distance.DISTANCE_KM,
    distance.DISTANCE_KM / assumptions.TRUCK_SPEED_KMH as HOURS_TO_MARKET,
    origin_price.PRICE_PER_KG as ORIGIN_PRICE_PER_KG,
    market_price.PRICE_PER_KG as MARKET_PRICE_PER_KG,
    coalesce(market_price.CURRENCY, origin_price.CURRENCY, clock.CURRENCY) as CURRENCY,
    assumptions.TRUCK_SPEED_KMH,
    assumptions.FREIGHT_INR_PER_KG_KM,
    market_price.PRICE_PER_KG
        - origin_price.PRICE_PER_KG
        - distance.DISTANCE_KM * assumptions.FREIGHT_INR_PER_KG_KM
        as ARBITRAGE_MARGIN_PER_KG,
    distance.DISTANCE_KM / assumptions.TRUCK_SPEED_KMH
        <= clock.TIME_TO_SPOILAGE_HOURS as IS_REACHABLE

from {{ ref('int_time_to_spoilage') }} as clock
inner join {{ ref('int_market_distance') }} as distance
    on upper(trim(clock.ORIGIN)) = distance.ORIGIN_MARKET
inner join latest_price as origin_price
    on upper(trim(clock.COMMODITY)) = origin_price.COMMODITY_KEY
    and upper(trim(clock.ORIGIN)) = origin_price.MARKET_KEY
inner join latest_price as market_price
    on upper(trim(clock.COMMODITY)) = market_price.COMMODITY_KEY
    and distance.MARKET_KEY = market_price.MARKET_KEY
cross join assumptions
