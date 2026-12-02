{% macro try_to_timestamp(column_name) %}
  {% if target.type == 'snowflake' %}
    try_to_timestamp_ntz({{ column_name }}::varchar)
  {% else %}
    case
      when nullif(trim({{ column_name }}::text), '') is null then null
      else {{ column_name }}::timestamp
    end
  {% endif %}
{% endmacro %}
