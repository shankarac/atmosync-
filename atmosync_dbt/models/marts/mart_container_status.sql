{{ config(materialized='table') }}

with ranked as (

    select
        *,
        row_number() over (
            partition by CONTAINER_ID
            order by RECORDED_AT desc
        ) as _latest_reading

    from {{ ref('mart_route_history') }}

),

latest as (

    select *
    from ranked
    where _latest_reading = 1

),

counts as (

    select
        CONTAINER_ID,
        count(*) as READING_COUNT,
        sum(case when STATUS = 'RISK' then 1 else 0 end) as RISK_READING_COUNT

    from {{ ref('mart_route_history') }}
    group by CONTAINER_ID

)

select
    latest.CONTAINER_ID,
    latest.COMMODITY,
    latest.ORIGIN,
    latest.DESTINATION,
    latest.ROUTE,
    latest.RECORDED_AT as LAST_RECORDED_AT,
    latest.TEMPERATURE,
    latest.HUMIDITY,
    latest.VIBRATION,
    latest.STATUS,
    latest.TRANSPORT_STATUS,
    latest.PRICE_PER_KG,
    latest.CURRENCY,
    counts.READING_COUNT,
    counts.RISK_READING_COUNT

from latest
inner join counts
    on latest.CONTAINER_ID = counts.CONTAINER_ID
