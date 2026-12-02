{% macro apply_snowflake_clustering() %}
  {% if execute and target.type == 'snowflake' and target.name == 'prod' %}
    {% set raw_sensor = source('avocado_raw', 'avocado_sensor_data') %}
    {% set ddl %}
      alter table {{ raw_sensor }} cluster by (CONTAINER_ID, RECORDED_AT)
    {% endset %}
    {% do run_query(ddl) %}
    {{ log("Clustered " ~ raw_sensor ~ " by (CONTAINER_ID, RECORDED_AT)", info=True) }}
  {% endif %}
{% endmacro %}
