with haul as (

    select *
    from (
        values
            ('temperature_drift', 'Delhi',     1570::float, 33.52::float, false, 18.62::float),
            ('humidity_spike',    'Chennai',    346,        34.52,         true,  -41.92),
            ('normal',            'Mumbai',     710,        33.00,         true,   5.80),
            ('keep_booked',       'Mumbai',     710,        30.00,         true,   5.80)
    ) as scenario (
        scenario,
        market,
        distance_km,
        shelf_hours,
        expected_reachable,
        expected_margin
    )

),

priced as (

    select
        scenario,
        market,
        distance_km,
        distance_km / {{ var('truck_speed_kmh') }} as hours_to_market,
        shelf_hours,
        expected_reachable,
        case market
            when 'Delhi' then 195
            when 'Chennai' then 180
            when 'Mumbai' then 205
            when 'Bangalore' then 215
            else 185
        end as market_price,
        case
            when scenario = 'humidity_spike' then 215
            else 185
        end as origin_price,
        expected_margin
    from haul

)

select
    scenario

from priced

where (
        distance_km / {{ var('truck_speed_kmh') }} <= shelf_hours
      ) <> expected_reachable
   or abs(
        market_price
        - origin_price
        - distance_km * {{ var('freight_inr_per_kg_km') }}
        - expected_margin
      ) > 0.02
