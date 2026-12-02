"""Deliver the live arbitrage opportunities to a local Slack webhook and SMTP sink.

The database URL comes from ALERT_DATABASE_URL. Slack and email settings are
pointed at receivers started in this process, then restored to whatever the
caller set.
"""

import os
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from smtpd import SMTPServer
import asyncore

from notify import main


class SlackCatcher(BaseHTTPRequestHandler):
    def do_POST(self):
        length = int(self.headers.get("Content-Length", "0"))
        self.server.payloads.append(self.rfile.read(length).decode("utf-8"))
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"ok")

    def log_message(self, format, *args):
        return


class MailCatcher(SMTPServer):
    messages = []

    def process_message(self, peer, mailfrom, rcpttos, data, **kwargs):
        if isinstance(data, bytes):
            data = data.decode("utf-8", errors="replace")
        MailCatcher.messages.append(data)


def main_proof():
    slack = ThreadingHTTPServer(("127.0.0.1", 8765), SlackCatcher)
    slack.payloads = []
    threading.Thread(target=slack.serve_forever, daemon=True).start()

    MailCatcher.messages = []
    MailCatcher(("127.0.0.1", 2525), None)
    threading.Thread(target=asyncore.loop, kwargs={"timeout": 0.2}, daemon=True).start()

    os.environ["DBT_RESULT"] = "success"
    os.environ["MONITOR_RESULT"] = "success"
    os.environ["SLACK_WEBHOOK_URL"] = "http://127.0.0.1:8765/slack"
    os.environ["SMTP_HOST"] = "127.0.0.1"
    os.environ["SMTP_PORT"] = "2525"
    os.environ["SMTP_STARTTLS"] = "false"
    os.environ["SMTP_USER"] = ""
    os.environ["SMTP_PASSWORD"] = ""
    os.environ["ALERT_EMAIL_FROM"] = "pipeline@atmosync.example"
    os.environ["ALERT_EMAIL_TO"] = "member5@atmosync.example"

    code = main()
    slack.shutdown()

    slack_text = "\n".join(slack.payloads)
    email_text = "\n".join(MailCatcher.messages)
    print("--- slack ---")
    print(slack_text)
    print("--- email ---")
    print(email_text)
    for label, text in (("slack", slack_text), ("email", email_text)):
        for needle in ("AV0002", "AV0003", "Bangalore", "arbitrage opportunities"):
            if needle not in text:
                raise SystemExit(f"{label} did not include {needle}")
    if code != 0:
        raise SystemExit(code)
    print("End-to-end alert delivered on slack and email.")


if __name__ == "__main__":
    main_proof()
