"""Unit tests for packages.infrastructure.email_notifier."""

from packages.infrastructure.config_manager import config_manager
from packages.infrastructure.email_notifier import send_alert_email


def test_send_alert_email_disabled_by_default(monkeypatch):
    monkeypatch.setattr(
        config_manager,
        "get_alert_email_config",
        lambda: {"enabled": False, "host": "", "port": 587, "user": "", "password": "", "recipient": "", "timeout": 5.0},
    )
    res = send_alert_email("Test", "Body")
    assert res["sent"] is False
    assert "ALERT_EMAIL_ENABLED" in res["reason"]


def test_send_alert_email_reports_missing_fields(monkeypatch):
    monkeypatch.setattr(
        config_manager,
        "get_alert_email_config",
        lambda: {"enabled": True, "host": "smtp.gmail.com", "port": 587, "user": "", "password": "", "recipient": "", "timeout": 5.0},
    )
    res = send_alert_email("Test", "Body")
    assert res["sent"] is False
    assert "SMTP_USER" in res["reason"]


def test_send_alert_email_uses_starttls_and_sends(monkeypatch):
    calls = []

    class FakeSMTP:
        def __init__(self, host, port, timeout=10.0):
            calls.append(("init", host, port, timeout))

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def ehlo(self):
            calls.append(("ehlo",))

        def starttls(self):
            calls.append(("starttls",))

        def login(self, user, password):
            calls.append(("login", user))

        def send_message(self, msg):
            calls.append(("send", msg["To"], msg["Subject"]))

    monkeypatch.setattr(
        config_manager,
        "get_alert_email_config",
        lambda: {
            "enabled": True,
            "host": "smtp.gmail.com",
            "port": 587,
            "user": "sender@example.com",
            "password": "app-password",
            "recipient": "alerts@example.com",
            "timeout": 5.0,
        },
    )
    monkeypatch.setattr("packages.infrastructure.email_notifier.smtplib.SMTP", FakeSMTP)

    res = send_alert_email("Pipeline Alert", "All good")
    assert res["sent"] is True
    assert ("starttls",) in calls
    assert ("login", "sender@example.com") in calls
    assert ("send", "alerts@example.com", "Pipeline Alert") in calls
