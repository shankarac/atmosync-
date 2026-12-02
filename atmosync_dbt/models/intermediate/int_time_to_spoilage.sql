{{ config(materialized='table') }}

with assumptions as (

    select
        cast({{ var('base_shelf_hours') }} as float) as BASE_SHELF_HOURS

),

readings as (

    select
        CONTAINER_ID,
        RECORDED_AT,
        TEMPERATURE,
        HUMIDITY,
        VIBRATION,
        lag(RECORDED_AT) over (
            partition by CONTAINER_ID
            order by RECORDED_AT
        ) as PREVIOUS_RECORDED_AT

    from {{ ref('mart_route_history') }}

),

burned as (

    select
        CONTAINER_ID,
        sum(
            case
                when PREVIOUS_RECORDED_AT is null then 0
                else {{ hours_between('PREVIOUS_RECORDED_AT', 'RECORDED_AT') }}
                    * {{ spoilage_rate('TEMPERATURE', 'HUMIDITY', 'VIBRATION') }}
            end
        ) as SHELF_HOURS_CONSUMED

    from readings
    group by CONTAINER_ID

)

select
    status.CONTAINER_ID,
    status.COMMODITY,
    status.ORIGIN,
    status.DESTINATION,
    status.ROUTE,
    status.STATUS,
    status.LAST_RECORDED_AT,
    status.TEMPERATURE,
    status.HUMIDITY,
    status.VIBRATION,
    status.PRICE_PER_KG,
    status.CURRENCY,
    assumptions.BASE_SHELF_HOURS,
    burned.SHELF_HOURS_CONSUMED,
    greatest(
        cast(0 as float),
        assumptions.BASE_SHELF_HOURS - burned.SHELF_HOURS_CONSUMED
    ) as TIME_TO_SPOILAGE_HOURS

from {{ ref('mart_container_status') }} as status
inner join burned
    on status.CONTAINER_ID = burned.CONTAINER_ID
cross join assumptions
