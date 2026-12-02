{# SAFE inside the band, including the edges.
   Humidity above 95 and at or under 98 is WARNING: the shelf clock
   speeds up, but the load is not rerouted. Temperature outside 4–7°C,
   humidity under 85 or above 98, and vibration above 4 are RISK. #}
{% macro sensor_status(temperature, humidity, vibration) %}
  case
    when {{ temperature }} is null
      or {{ humidity }} is null
      or {{ vibration }} is null then 'UNKNOWN'
    when {{ temperature }} < {{ var('temp_min') }}
      or {{ temperature }} > {{ var('temp_max') }}
      or {{ humidity }} < {{ var('humidity_min') }}
      or {{ humidity }} > {{ var('humidity_risk_max') }}
      or {{ vibration }} > {{ var('vibration_max') }} then 'RISK'
    when {{ humidity }} > {{ var('humidity_max') }} then 'WARNING'
    else 'SAFE'
  end
{% endmacro %}
