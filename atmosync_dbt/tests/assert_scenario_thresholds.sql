with readings as (

    select *
    from (
        values
            ('normal',              5.1::float, 88.0::float, 1.2::float, 'SAFE', 1.0::float),
            ('band_edge_warm',      7.0,        90.0,        1.0,         'SAFE', 1.0),
            ('band_edge_cold',      4.0,        90.0,        1.0,         'SAFE', 1.0),
            ('band_edge_humid',     5.0,        95.0,        1.0,         'SAFE', 1.0),
            ('band_edge_dry',       5.0,        85.0,        1.0,         'SAFE', 1.0),
            ('band_edge_vibration', 5.0,        90.0,        4.0,         'SAFE', 1.0),
            ('temperature_drift',   7.6,        90.0,        1.4,         'RISK', 1.48),
            ('humidity_warning',    5.2,        97.4,        1.0,         'WARNING', 1.36),
            ('humidity_spike',      5.7,        98.2,        0.9,         'RISK', 1.48),
            ('cold',                2.0,        90.0,        1.0,         'RISK', 2.0),
            ('dry_air',             5.0,        75.0,        1.0,         'RISK', 2.0),
            ('high_vibration',      5.0,        90.0,        8.0,         'RISK', 2.0),
            ('stacked',             9.0,        99.0,        8.0,         'RISK', 8.32)
    ) as scenario (
        scenario,
        temperature,
        humidity,
        vibration,
        expected_status,
        expected_rate
    )

)

select
    scenario

from readings

where {{ sensor_status('temperature', 'humidity', 'vibration') }} <> expected_status
   or abs(
        {{ spoilage_rate('temperature', 'humidity', 'vibration') }}
        - expected_rate
      ) > 0.001
