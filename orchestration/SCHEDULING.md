# Schedule handoff for Member 1

Member 1 owns the clock. Member 5 owns the Slack and email channels. The job builds the dbt project, checks warehouse time, generates the docs site, then calls the alert.

## When it runs

Every hour at minute 15 (`15 * * * *`). One run at a time. A late run is not cancelled by the next hour.

Both of these do the same work:

- GitHub Actions workflow `dbt schedule` (`.github/workflows/dbt-schedule.yml`). It also runs on `workflow_dispatch`.
- Airflow DAG `atmosync_dbt_schedule` (`orchestration/dags/atmosync_dbt_dag.py`). Set `ATMOSYNC_ROOT` to the repository root. Airflow 2.4 or newer.

## What the job builds

```text
dbt build --select +mv_at_risk_reroutes +mv_route_sensor_history --target prod
dbt docs generate --target prod
```

Target schema: `ATMOSYNC_DB.ATMOSYNC_ANALYTICS`. This job does not drop that schema. Pull-request builds use `CI_PR_<number>` and drop only that schema.

After a successful GitHub run, the docs site is the `dbt-docs` artifact (`index.html`, `manifest.json`, `catalog.json`). Open `index.html` and use the lineage graph. Locally, from `atmosync_dbt`:

```text
dbt docs generate
dbt docs serve
```

## What Member 1 sets

Snowflake, on the GitHub secrets or the Airflow worker:

- `SNOWFLAKE_ACCOUNT`, `SNOWFLAKE_USER`, `SNOWFLAKE_PASSWORD`
- `SNOWFLAKE_WAREHOUSE` (defaults to `COMPUTE_WH`)

The profile is `atmosync_dbt/ci/profiles.yml`. The scheduled target name is `prod`.

Member 5 sets `SLACK_WEBHOOK_URL` and/or `SMTP_HOST`, `SMTP_PORT`, `SMTP_USER`, `SMTP_PASSWORD`, `ALERT_EMAIL_FROM`, `ALERT_EMAIL_TO`. If those are empty, the alert is written to the job log and nothing is sent.

## Order of tasks

1. `dbt_build` writes the marts and materialized views.
2. `dbt_docs` writes the documentation site from that build.
3. `warehouse_monitor` fails the run when a query in the window exceeds 180 seconds.
4. `notify_member_5` runs even when an earlier task failed. It stays quiet when the build and monitor succeeded and no container is at risk.
