# AtmoSync final schema

Column descriptions and the lineage graph are the dbt docs site. Generate it with `dbt docs generate` from this directory. Member 1's hourly job writes the same site after each production build.

Database: `ATMOSYNC_DB`.

| Schema | Used for |
|---|---|
| `ATMOSYNC_DB_RAW` | Kafka landing table. Not rebuilt by dbt. |
| `ATMOSYNC_ANALYTICS` | Scheduled dbt build, every hour. |
| `CI_PR_<number>` | Pull-request build. Dropped after the check. |

Postgres builds used by the local Superset dashboard use schema `public` in database `atmosync`. Clustering keys are Snowflake-only. The same models are materialized views there so the SQL can be tested.

## Raw

`ATMOSYNC_DB.ATMOSYNC_DB_RAW.AVOCADO_SENSOR_DATA`

One row per sensor message. The prod dbt run clusters it by `(CONTAINER_ID, RECORDED_AT)`, which is how the stream is filtered and how staging reads a container's history. Pull-request runs do not alter this table.

## Staging and reference

| Relation | Materialization | Grain |
|---|---|---|
| `stg_avocado_iot` | view | One cleaned reading. Drops rows with no container or timestamp. |
| `avocado_pricing` | seed | Wholesale price for a commodity, market, and day. |
| `market_distances` | seed | One direction of a road distance, in kilometres. |

## Intermediate

| Relation | Materialization | Snowflake cluster | Grain |
|---|---|---|---|
| `int_avocado_analytics` | table | `(CONTAINER_ID, RECORDED_AT)` | One reading with the latest origin-market price on or before that reading. |
| `int_market_distance` | table | — | Road kilometres from an origin to every market, including a zero-distance row for staying put. |
| `int_time_to_spoilage` | table | — | One row per container. Hours of shelf life remaining. |
| `int_arbitrage_margin` | table | — | One row per container and candidate market. Margin after freight, and whether the truck arrives in time. |

`int_avocado_analytics` is clustered because the route-history build and the sensor charts both look up a container at a point in time.

## Marts

| Relation | Materialization | Snowflake cluster | Grain |
|---|---|---|---|
| `mart_route_history` | incremental merge | `(RECORDED_AT, CONTAINER_ID)` | One row per container reading. This is the large table. |
| `mart_container_status` | table | — | Latest reading for each container. One row per container, so clustering would not prune it. |
| `mart_spoilage_arbitrage` | table | `(STATUS, CONTAINER_ID)` | The reroute decision for each container. |

`mart_route_history` is clustered on `RECORDED_AT` first so the hourly job, which only merges readings at or after the latest timestamp, skips older micro-partitions. `CONTAINER_ID` is second so a single container's history stays together.

`mart_spoilage_arbitrage` is clustered on `STATUS` first. At-risk rows are the rare set. A query for `STATUS = 'RISK'` does not read the safe containers.

## Materialized views

Snowflake maintains these when the underlying mart changes. They are the fast path.

| View | Base table | Snowflake cluster | What it keeps |
|---|---|---|---|
| `mv_route_sensor_history` | `mart_route_history` | `(RECORDED_AT, CONTAINER_ID)` | Container, route, timestamp, temperature, humidity, vibration, and status. Price columns are left out. |
| `mv_at_risk_reroutes` | `mart_spoilage_arbitrage` | `(CONTAINER_ID)` | Rows where `STATUS = 'RISK'` and a recommended market is set. |

The hourly alert reads `mv_at_risk_reroutes`. Sensor charts should read `mv_route_sensor_history`. The full marts remain the tables of record.

## Query shapes these objects serve

- New readings since the last load: `mart_route_history` filtered on `RECORDED_AT`.
- Temperature, humidity, and vibration by container: `mv_route_sensor_history`.
- Which at-risk container should go to which market: `mv_at_risk_reroutes`.
- Latest state of every container, including safe ones: `mart_container_status` and `mart_spoilage_arbitrage`.
