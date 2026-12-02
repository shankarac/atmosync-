"""Report Snowflake query time and warehouse credits for this CI run."""

import os
import sys

import snowflake.connector
from snowflake.connector.errors import ProgrammingError


PERFORMANCE_SQL = r"""
select
    query_id,
    round(total_elapsed_time / 1000, 2) as elapsed_seconds,
    round(execution_time / 1000, 2) as execution_seconds,
    bytes_scanned,
    coalesce(credits_used_cloud_services, 0) as cloud_credits,
    left(regexp_replace(query_text, '\s+', ' '), 160) as query_text
from table(information_schema.query_history(
    end_time_range_start => dateadd('hour', -6, current_timestamp()),
    result_limit => 1000
))
where start_time >= to_timestamp_ntz(%(ci_start)s)
  and execution_status = 'SUCCESS'
  and warehouse_name = upper(%(warehouse)s)
order by total_elapsed_time desc
"""

COST_SQL = """
select
    coalesce(round(sum(credits_used), 4), 0) as credits_used,
    coalesce(round(sum(credits_used_compute), 4), 0) as compute_credits,
    coalesce(round(sum(credits_used_cloud_services), 4), 0) as cloud_credits
from table(information_schema.warehouse_metering_history(
    date_range_start => dateadd('day', -1, current_timestamp())
))
where warehouse_name = upper(%(warehouse)s)
"""


def connect():
    return snowflake.connector.connect(
        account=os.environ["SNOWFLAKE_ACCOUNT"],
        user=os.environ["SNOWFLAKE_USER"],
        password=os.environ["SNOWFLAKE_PASSWORD"],
        warehouse=os.environ.get("SNOWFLAKE_WAREHOUSE", "COMPUTE_WH"),
        database=os.environ.get("SNOWFLAKE_DATABASE", "ATMOSYNC_DB"),
    )


def write_summary(lines):
    print("\n".join(lines))
    summary_path = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary_path:
        with open(summary_path, "a", encoding="utf-8") as summary:
            summary.write("\n".join(lines) + "\n")


def main():
    ci_start = os.environ.get("CI_START")
    warehouse = os.environ.get("SNOWFLAKE_WAREHOUSE", "COMPUTE_WH")
    max_seconds = float(os.environ.get("MAX_QUERY_SECONDS", "180"))

    if not ci_start:
        print("CI_START is not set.", file=sys.stderr)
        return 1

    connection = connect()
    try:
        cursor = connection.cursor()
        cursor.execute(
            PERFORMANCE_SQL,
            {"ci_start": ci_start, "warehouse": warehouse},
        )
        queries = cursor.fetchall()

        query_count = len(queries)
        elapsed = [row[1] or 0 for row in queries]
        cloud_credits = sum(row[4] or 0 for row in queries)
        max_elapsed = max(elapsed) if elapsed else 0
        avg_elapsed = sum(elapsed) / query_count if query_count else 0
        bytes_scanned = sum(row[3] or 0 for row in queries)

        lines = [
            "## Snowflake query performance",
            f"- Warehouse: `{warehouse}`",
            f"- Queries since {ci_start} UTC: {query_count}",
            f"- Average elapsed time: {avg_elapsed:.2f}s",
            f"- Slowest query: {max_elapsed:.2f}s",
            f"- Bytes scanned: {bytes_scanned}",
            f"- Cloud-services credits in these queries: {cloud_credits:.6f}",
            "",
            "| Seconds | Bytes scanned | Query |",
            "| --- | --- | --- |",
        ]
        for row in queries[:5]:
            elapsed_seconds = row[1] or 0
            lines.append(
                f"| {elapsed_seconds:.2f} | {row[3] or 0} | {row[5]} |"
            )
        if not queries:
            lines.append("| 0 | 0 | No queries recorded for this run. |")

        lines.extend(["", "## Warehouse cost", ""])
        try:
            cursor.execute(COST_SQL, {"warehouse": warehouse})
            credits, compute_credits, metering_cloud = cursor.fetchone()
            lines.extend(
                [
                    f"- Credits used by `{warehouse}` in the last 24 hours: {credits}",
                    f"- Compute credits: {compute_credits}",
                    f"- Cloud-services credits: {metering_cloud}",
                ]
            )
        except ProgrammingError as error:
            lines.append(
                "- Warehouse credit history is not available to this role. "
                f"Grant MONITOR on `{warehouse}` to include it. ({error.errno})"
            )
            lines.append(
                f"- Cloud-services credits observed on this run: {cloud_credits:.6f}"
            )

        write_summary(lines)

        if max_elapsed > max_seconds:
            print(
                f"Slowest query took {max_elapsed:.2f}s, "
                f"over the {max_seconds:.0f}s budget.",
                file=sys.stderr,
            )
            return 1
        return 0
    finally:
        connection.close()


if __name__ == "__main__":
    sys.exit(main())
