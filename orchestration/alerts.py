"""Alert contract for Member 5.

The scheduled pipeline calls dispatch() with one event. Member 5 turns on a
channel by setting environment variables. No channel is hardcoded.

Slack: SLACK_WEBHOOK_URL
Email: SMTP_HOST, SMTP_PORT, SMTP_USER, SMTP_PASSWORD, ALERT_EMAIL_FROM, ALERT_EMAIL_TO

Event keys:
  outcome          "success" or "failure"
  dbt_result       dbt build step result
  monitor_result   warehouse monitor step result
  at_risk          arbitrage opportunities: reroutes with a positive gain
"""

import json
import smtplib
import urllib.request
from email.message import EmailMessage


def opportunities(rows):
    """A reroute with a positive gain is an arbitrage opportunity."""
    kept = []
    for row in rows or []:
        if row.get("recommended_action") != "REROUTE" or not row.get("recommended_market"):
            continue
        try:
            gain = float(row.get("gain_per_kg"))
        except (TypeError, ValueError):
            continue
        if gain <= 0:
            continue
        kept.append(row)
    return kept


def should_notify(event):
    if event.get("outcome") != "success":
        return True
    if event.get("dbt_result") not in (None, "success"):
        return True
    if event.get("monitor_result") not in (None, "success", "skipped"):
        return True
    return bool(event.get("at_risk"))


def render_alert(event):
    outcome = event.get("outcome", "failure")
    at_risk = event.get("at_risk") or []
    lines = [
        f"AtmoSync arbitrage: {outcome}",
        f"dbt build: {event.get('dbt_result', 'unknown')}",
        f"warehouse monitor: {event.get('monitor_result', 'unknown')}",
        f"arbitrage opportunities: {len(at_risk)}",
    ]
    if event.get("detail"):
        lines.append(str(event["detail"]))
    for row in at_risk:
        lines.append(
            "{container_id}: {origin} -> {destination}, "
            "reroute to {recommended_market} "
            "({hours_left}h left, gain {gain_per_kg} INR/kg)".format(**row)
        )
    if not at_risk and outcome == "success":
        lines.append("No arbitrage opportunities.")
    return "\n".join(lines)


def send_slack(text, webhook_url, opener=urllib.request.urlopen):
    payload = json.dumps({"text": text}).encode("utf-8")
    request = urllib.request.Request(
        webhook_url,
        data=payload,
        headers={"Content-Type": "application/json"},
    )
    with opener(request, timeout=15) as response:
        status = getattr(response, "status", 200)
        if status >= 300:
            raise RuntimeError(f"Slack webhook returned {status}")


def send_email(text, env):
    message = EmailMessage()
    message["Subject"] = text.splitlines()[0]
    message["From"] = env["ALERT_EMAIL_FROM"]
    message["To"] = env["ALERT_EMAIL_TO"]
    message.set_content(text)
    with smtplib.SMTP(env["SMTP_HOST"], int(env.get("SMTP_PORT", "587")), timeout=20) as smtp:
        if str(env.get("SMTP_STARTTLS", "true")).lower() not in ("0", "false", "no"):
            smtp.starttls()
        if env.get("SMTP_USER"):
            smtp.login(env["SMTP_USER"], env["SMTP_PASSWORD"])
        smtp.send_message(message)


def dispatch(event, env, slack_sender=send_slack, email_sender=send_email):
    """Send the alert on every configured channel. Returns the channel names."""
    if not should_notify(event):
        return []

    text = render_alert(event)
    sent = []
    webhook = env.get("SLACK_WEBHOOK_URL", "").strip()
    if webhook:
        slack_sender(text, webhook)
        sent.append("slack")

    if env.get("SMTP_HOST") and env.get("ALERT_EMAIL_TO") and env.get("ALERT_EMAIL_FROM"):
        email_sender(text, env)
        sent.append("email")

    if not sent:
        print(text)
        return ["log"]
    return sent
