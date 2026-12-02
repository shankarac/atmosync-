{% macro try_to_double(column_name) %}
  {% if target.type == 'snowflake' %}
    try_to_double({{ column_name }}::varchar)
  {% else %}
    case
      when {{ column_name }}::text ~ '^-?[0-9]+(\.[0-9]+)?$'
        then {{ column_name }}::double precision
    end
  {% endif %}
{% endmacro %}
