{% macro hours_between(start_ts, end_ts) %}
  {% if target.type == 'snowflake' %}
    datediff('second', {{ start_ts }}, {{ end_ts }}) / 3600.0
  {% else %}
    extract(epoch from ({{ end_ts }} - {{ start_ts }})) / 3600.0
  {% endif %}
{% endmacro %}
