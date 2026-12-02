{% docs __overview__ %}

# AtmoSync

Sensor readings land in Snowflake, dbt turns them into container status, route history, and a spoilage-arbitrage decision, and Superset reads the marts.

## Lineage

```text
avocado_sensor_data
  -> stg_avocado_iot
  -> int_avocado_analytics          (+ avocado_pricing)
  -> mart_route_history
       -> mart_container_status
       -> mv_route_sensor_history
       -> int_time_to_spoilage
            -> int_arbitrage_margin  (+ int_market_distance, avocado_pricing)
                 -> mart_spoilage_arbitrage
                      -> mv_at_risk_reroutes
```

`market_distances` feeds `int_market_distance` only.

## Who reads what

- Operations dashboard: `mart_container_status`, `mart_route_history`, `avocado_pricing`.
- Spoilage dashboard: `mart_spoilage_arbitrage`.
- Sensor charts can use `mv_route_sensor_history`.
- Hourly alert: `mv_at_risk_reroutes`.

## Schedule

Member 1 runs this project every hour at minute 15, target `prod`, schema `ATMOSYNC_ANALYTICS`. The selector is `+mv_at_risk_reroutes +mv_route_sensor_history`. After a successful build the same job generates this documentation site. The runbook is `orchestration/SCHEDULING.md`.

{% enddocs %}
