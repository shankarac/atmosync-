{{ config(materialized='table') }}

with directed as (

    select
        origin_market,
        destination_market,
        distance_km
    from {{ ref('market_distances') }}

    union all

    select
        destination_market as origin_market,
        origin_market as destination_market,
        distance_km
    from {{ ref('market_distances') }}

),

markets as (

    select distinct origin_market as market_name
    from directed

    union

    select distinct destination_market
    from directed

),

pairs as (

    select
        origin_market,
        destination_market as market_name,
        distance_km
    from directed

    union all

    select
        market_name as origin_market,
        market_name,
        0 as distance_km
    from markets

)

select
    upper(trim(origin_market)) as ORIGIN_MARKET,
    upper(trim(market_name)) as MARKET_KEY,
    max(market_name) as MARKET_NAME,
    max(distance_km) as DISTANCE_KM

from pairs
group by
    upper(trim(origin_market)),
    upper(trim(market_name))
