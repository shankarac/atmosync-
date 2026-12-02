
{{ config(materialized='view') }}

SELECT
    TRIM(CONTAINER_ID) AS CONTAINER_ID,

    INITCAP(TRIM(COMMODITY)) AS COMMODITY,

    {{ try_to_double('TEMPERATURE') }} AS TEMPERATURE,

    {{ try_to_double('HUMIDITY') }} AS HUMIDITY,

    {{ try_to_double('VIBRATION') }} AS VIBRATION,

    {{ sensor_status(
        try_to_double('TEMPERATURE'),
        try_to_double('HUMIDITY'),
        try_to_double('VIBRATION')
    ) }} AS STATUS,

    {{ try_to_timestamp('RECORDED_AT') }} AS RECORDED_AT,

    TRIM(ORIGIN) AS ORIGIN,

    TRIM(DESTINATION) AS DESTINATION,

    UPPER(TRIM(TRANSPORT_STATUS)) AS TRANSPORT_STATUS

FROM {{ source('avocado_raw', 'avocado_sensor_data') }}

WHERE
    CONTAINER_ID IS NOT NULL
    AND RECORDED_AT IS NOT NULL
