"""Hourly AtmoSync dbt schedule. Member 1 owns this DAG.

Airflow runs the same steps as the GitHub Actions schedule:
dbt build, dbt docs, warehouse monitoring, then the Slack/email alert
for Member 5. The runbook is orchestration/SCHEDULING.md.
Set ATMOSYNC_ROOT to the repository root. Snowflake and alert settings
come from the worker environment, not from this file.
"""

import os
from datetime import datetime, timedelta
from pathlib import Path

from airflow import DAG
from airflow.operators.bash import BashOperator
from airflow.operators.python import PythonOperator

REPO = Path(os.environ.get("ATMOSYNC_ROOT", Path(__file__).resolve().parents[2]))
DBT_DIR = REPO / "atmosync_dbt"
RUN_DIR = REPO / "orchestration" / ".run"
PIPELINE_ENV = {
    "SNOWFLAKE_ACCOUNT": os.environ.get("SNOWFLAKE_ACCOUNT", ""),
    "SNOWFLAKE_USER": os.environ.get("SNOWFLAKE_USER", ""),
    "SNOWFLAKE_PASSWORD": os.environ.get("SNOWFLAKE_PASSWORD", ""),
    "SNOWFLAKE_WAREHOUSE": os.environ.get("SNOWFLAKE_WAREHOUSE", "COMPUTE_WH"),
    "SNOWFLAKE_DATABASE": os.environ.get("SNOWFLAKE_DATABASE", "ATMOSYNC_DB"),
    "SNOWFLAKE_SCHEMA": os.environ.get("SNOWFLAKE_SCHEMA", "ATMOSYNC_ANALYTICS"),
    "DBT_PROFILES_DIR": os.environ.get("DBT_PROFILES_DIR", str(DBT_DIR / "ci")),
    "SLACK_WEBHOOK_URL": os.environ.get("SLACK_WEBHOOK_URL", ""),
    "SMTP_HOST": os.environ.get("SMTP_HOST", ""),
    "SMTP_PORT": os.environ.get("SMTP_PORT", "587"),
    "SMTP_USER": os.environ.get("SMTP_USER", ""),
    "SMTP_PASSWORD": os.environ.get("SMTP_PASSWORD", ""),
    "ALERT_EMAIL_FROM": os.environ.get("ALERT_EMAIL_FROM", ""),
    "ALERT_EMAIL_TO": os.environ.get("ALERT_EMAIL_TO", ""),
    "MAX_QUERY_SECONDS": os.environ.get("MAX_QUERY_SECONDS", "180"),
}


def notify_member_5(**context):
    import sys

    sys.path.insert(0, str(REPO / "orchestration"))
    states = {
        task.task_id: task.state
        for task in context["dag_run"].get_task_instances()
    }
    os.environ["DBT_RESULT"] = "success" if states.get("dbt_build") == "success" else "failure"
    os.environ["MONITOR_RESULT"] = (
        "success" if states.get("warehouse_monitor") == "success" else "failure"
    )
    os.environ.update(PIPELINE_ENV)
    from notify import main

    main()


with DAG(
    dag_id="atmosync_dbt_schedule",
    schedule="15 * * * *",
    start_date=datetime(2026, 12, 1),
    catchup=False,
    max_active_runs=1,
    default_args={
        "owner": "member_1",
        "retries": 1,
        "retry_delay": timedelta(minutes=5),
    },
    tags=["atmosync", "dbt"],
) as dag:
    dbt_build = BashOperator(
        task_id="dbt_build",
        cwd=str(DBT_DIR),
        env=PIPELINE_ENV,
        bash_command=(
            f"mkdir -p '{RUN_DIR}' && "
            f"date -u +'%Y-%m-%d %H:%M:%S' > '{RUN_DIR}/ci_start' && "
            "dbt deps && dbt build --select +mv_at_risk_reroutes +mv_route_sensor_history --target prod"
        ),
    )
    dbt_docs = BashOperator(
        task_id="dbt_docs",
        cwd=str(DBT_DIR),
        env=PIPELINE_ENV,
        bash_command="dbt docs generate --target prod",
    )
    warehouse_monitor = BashOperator(
        task_id="warehouse_monitor",
        cwd=str(DBT_DIR),
        env=PIPELINE_ENV,
        bash_command=(
            f"export CI_START=$(cat '{RUN_DIR}/ci_start') && "
            "python scripts/monitor_snowflake.py"
        ),
    )
    alert = PythonOperator(
        task_id="notify_member_5",
        python_callable=notify_member_5,
        trigger_rule="all_done",
    )
    dbt_build >> dbt_docs >> warehouse_monitor >> alert
