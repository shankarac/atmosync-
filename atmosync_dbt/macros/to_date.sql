{% macro to_date(column_name) %}
  {% if target.type == 'snowflake' %}
    to_date({{ column_name }})
  {% else %}
    cast({{ column_name }} as date)
  {% endif %}
{% endmacro %}
