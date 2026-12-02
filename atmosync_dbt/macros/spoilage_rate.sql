{# Hours of shelf life burned per hour on the road.
   In the safe band the clock runs at 1. Outside it, heat, chilling,
   dry air, and vibration burn the clock faster. The rates multiply. #}
{% macro spoilage_rate(temperature, humidity, vibration) %}
  (
    case
      when {{ temperature }} > {{ var('temp_max') }}
        then 1 + ({{ temperature }} - {{ var('temp_max') }}) * {{ var('heat_burn_per_degree') }}
      when {{ temperature }} < {{ var('temp_min') }}
        then 1 + ({{ var('temp_min') }} - {{ temperature }}) * {{ var('cold_burn_per_degree') }}
      else 1
    end
    * case
      when {{ humidity }} > {{ var('humidity_max') }}
        then 1 + ({{ humidity }} - {{ var('humidity_max') }}) * {{ var('wet_burn_per_point') }}
      when {{ humidity }} < {{ var('humidity_min') }}
        then 1 + ({{ var('humidity_min') }} - {{ humidity }}) * {{ var('dry_burn_per_point') }}
      else 1
    end
    * case
      when {{ vibration }} > {{ var('vibration_max') }}
        then 1 + ({{ vibration }} - {{ var('vibration_max') }}) * {{ var('vibration_burn_per_unit') }}
      else 1
    end
  )
{% endmacro %}
