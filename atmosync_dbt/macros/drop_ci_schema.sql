{% macro drop_ci_schema() %}
  {% if target.name == 'ci' and target.schema.upper().startswith('CI_PR') %}
    {% set drop_sql %}
      drop schema if exists {{ target.database }}.{{ target.schema }} cascade
    {% endset %}
    {% do run_query(drop_sql) %}
    {{ log("Dropped CI schema " ~ target.database ~ "." ~ target.schema, info=True) }}
  {% else %}
    {{ log("Refusing to drop schema " ~ target.database ~ "." ~ target.schema, info=True) }}
  {% endif %}
{% endmacro %}
