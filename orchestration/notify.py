"""Build the pipeline event and hand it to the Member 5 alert channels."""

import os
import re
import sys

from alerts import dispatch, opportunities

IDENTIFIER = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")

AT_RISK_SQL = """
select
    container_id,
    origin,
    destination,
    recommended_market,
    recommended_action,
    round(time_to_spoilage_hours, 1) as hours_left,
    round(margin_gain_per_kg, 1) as gain_per_kg
from {database}.{schema}.mv_at_risk_reroutes
where status = 'RISK'
  and recommended_action = 'REROUTE'
  and recommended_market is not null
  and margin_gain_per_kg > 0
order by container_id
"""

LOCAL_OPPORTUNITY_SQL = """
select
    container_id,
    origin,
    destination,
    recommended_market,
    recommended_action,
    round(time_to_spoilage_hours::numeric, 1) as hours_left,
    round(margin_gain_per_kg::numeric, 1) as gain_per_kg
from mart_spoilage_arbitrage
where status = 'RISK'
  and recommended_action = 'REROUTE'
  and recommended_market is not null
  and margin_gain_per_kg > 0
order by container_id
"""


def checked_identifier(value, label):
    if not IDENTIFIER.match(value or ""):
        raise ValueError(f"{label} must be a plain identifier")
    return value


def fetch_postgres(env):
    import psycopg

    with psycopg.connect(env["ALERT_DATABASE_URL"]) as connection:
        with connection.cursor() as cursor:
            cursor.execute(LOCAL_OPPORTUNITY_SQL)
            columns = [column[0].lower() for column in cursor.description]
            return [dict(zip(columns, row)) for row in cursor.fetchall()]


def fetch_at_risk(env):
    if env.get("ALERT_DATABASE_URL"):
        return fetch_postgres(env)
    import snowflake.connector

    database = checked_identifier(env.get("SNOWFLAKE_DATABASE", "ATMOSYNC_DB"), "database")
    schema = checked_identifier(env.get("SNOWFLAKE_SCHEMA", "ATMOSYNC_ANALYTICS"), "schema")
    connection = snowflake.connector.connect(
        account=env["SNOWFLAKE_ACCOUNT"],
        user=env["SNOWFLAKE_USER"],
        password=env["SNOWFLAKE_PASSWORD"],
        warehouse=env.get("SNOWFLAKE_WAREHOUSE", "COMPUTE_WH"),
        database=database,
        schema=schema,
    )
    try:
        cursor = connection.cursor()
        cursor.execute(AT_RISK_SQL.format(database=database, schema=schema))
        columns = [column[0].lower() for column in cursor.description]
        return [dict(zip(columns, row)) for row in cursor.fetchall()]
    finally:
        connection.close()


def outcome_of(dbt_result, monitor_result):
    if dbt_result != "success" or monitor_result == "failure":
        return "failure"
    return "success"


def build_event(env, fetcher=fetch_at_risk):
    dbt_result = env.get("DBT_RESULT", "success")
    monitor_result = env.get("MONITOR_RESULT", "skipped")
    event = {
        "source": "atmosync",
        "pipeline": "dbt",
        "dbt_result": dbt_result,
        "monitor_result": monitor_result,
        "outcome": outcome_of(dbt_result, monitor_result),
        "at_risk": [],
    }
    if dbt_result == "success" and (
        env.get("SNOWFLAKE_ACCOUNT") or env.get("ALERT_DATABASE_URL")
    ):
        try:
            event["at_risk"] = opportunities(fetcher(env))
        except Exception as error:
            event["outcome"] = "failure"
            source = (
                "mart_spoilage_arbitrage"
                if env.get("ALERT_DATABASE_URL")
                else "mv_at_risk_reroutes"
            )
            event["detail"] = f"Could not read {source}: {error}"
    return event


def main():
    event = build_event(os.environ)
    sent = dispatch(event, os.environ)
    if sent:
        print("Alert delivered: " + ", ".join(sent))
    else:
        print("No alert. The schedule succeeded and there is no arbitrage opportunity.")
    return 0


if __name__ == "__main__":
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    sys.exit(main())
