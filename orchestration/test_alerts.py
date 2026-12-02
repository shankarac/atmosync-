import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from alerts import dispatch, opportunities, render_alert, should_notify
from notify import build_event, checked_identifier, outcome_of


REROUTE = {
    "container_id": "AV0002",
    "origin": "Hyderabad",
    "destination": "Delhi",
    "recommended_market": "Bangalore",
    "recommended_action": "REROUTE",
    "hours_left": 33.5,
    "gain_per_kg": 40.0,
}


class AlertTests(unittest.TestCase):
    def test_healthy_pipeline_stays_quiet(self):
        event = {
            "outcome": "success",
            "dbt_result": "success",
            "monitor_result": "success",
            "at_risk": [],
        }
        self.assertFalse(should_notify(event))
        self.assertEqual(dispatch(event, {}), [])

    def test_reroute_message_names_the_market(self):
        event = {
            "outcome": "success",
            "dbt_result": "success",
            "monitor_result": "success",
            "at_risk": [REROUTE],
        }
        text = render_alert(event)
        self.assertIn("AV0002", text)
        self.assertIn("Bangalore", text)
        self.assertIn("Delhi", text)
        self.assertIn("gain 40.0 INR/kg", text)

    def test_keep_is_not_an_arbitrage_opportunity(self):
        kept = {
            **REROUTE,
            "container_id": "AV0009",
            "recommended_action": "KEEP",
            "gain_per_kg": 0,
        }
        self.assertEqual(opportunities([kept, {**REROUTE, "gain_per_kg": 0}]), [])
        self.assertEqual(len(opportunities([REROUTE])), 1)

    def test_failure_alerts_without_a_reroute(self):
        event = {
            "outcome": "failure",
            "dbt_result": "failure",
            "monitor_result": "skipped",
            "at_risk": [],
        }
        self.assertTrue(should_notify(event))
        self.assertIn("failure", render_alert(event))

    def test_missing_channels_log_the_alert_and_do_not_call_out(self):
        calls = []
        event = {
            "outcome": "success",
            "dbt_result": "success",
            "monitor_result": "success",
            "at_risk": [REROUTE],
        }
        sent = dispatch(
            event,
            {},
            slack_sender=lambda text, url: calls.append(url),
            email_sender=lambda text, env: calls.append(env),
        )
        self.assertEqual(sent, ["log"])
        self.assertEqual(calls, [])

    def test_member_5_slack_and_email_both_receive_the_reroute(self):
        sent_to = []

        def slack(text, url):
            sent_to.append(("slack", url, text))

        def email(text, env):
            sent_to.append(("email", env["ALERT_EMAIL_TO"], text))

        event = {
            "outcome": "success",
            "dbt_result": "success",
            "monitor_result": "skipped",
            "at_risk": [REROUTE],
        }
        sent = dispatch(
            event,
            {
                "SLACK_WEBHOOK_URL": "https://hooks.slack.example/member5",
                "SMTP_HOST": "smtp.example",
                "ALERT_EMAIL_FROM": "pipeline@atmosync.example",
                "ALERT_EMAIL_TO": "member5@atmosync.example",
            },
            slack_sender=slack,
            email_sender=email,
        )
        self.assertEqual(sent, ["slack", "email"])
        self.assertIn("Bangalore", sent_to[0][2])
        self.assertEqual(sent_to[1][1], "member5@atmosync.example")

    def test_event_uses_the_mart_rows_member_5_will_see(self):
        rows = [REROUTE]

        def fetcher(env):
            self.assertEqual(env["SNOWFLAKE_ACCOUNT"], "account")
            return rows

        event = build_event(
            {
                "DBT_RESULT": "success",
                "MONITOR_RESULT": "success",
                "SNOWFLAKE_ACCOUNT": "account",
            },
            fetcher=fetcher,
        )
        self.assertEqual(event["at_risk"], rows)
        self.assertEqual(event["outcome"], "success")

    def test_monitor_failure_marks_the_pipeline_failed(self):
        self.assertEqual(outcome_of("success", "failure"), "failure")

    def test_schema_name_cannot_carry_sql(self):
        with self.assertRaises(ValueError):
            checked_identifier("ANALYTICS; drop schema public", "schema")


if __name__ == "__main__":
    unittest.main()
