"""
DataExtraction — Outbound Alert Email Notifier
===============================================
Sends operational alert emails via configured SMTP (STARTTLS on port 587 or
SSL on port 465). Reads configuration exclusively via ConfigManager; never
logs credentials.
"""

from __future__ import annotations

import logging
import smtplib
from email.message import EmailMessage
from typing import Any, Dict, Optional

from packages.infrastructure.config_manager import config_manager

logger = logging.getLogger("dataextraction.email_notifier")


def send_alert_email(
    subject: str,
    body: str,
    recipient: Optional[str] = None,
    *,
    force: bool = False,
) -> Dict[str, Any]:
    """
    Send an alert email using ConfigManager.get_alert_email_config().

    Returns a structured status dict rather than raising on transient SMTP failures,
    so caller pipelines are never crashed by notification delivery issues.
    """
    cfg = config_manager.get_alert_email_config()
    if not cfg["enabled"] and not force:
        return {"sent": False, "reason": "ALERT_EMAIL_ENABLED is false"}

    host = cfg["host"]
    port = int(cfg["port"])
    user = cfg["user"]
    password = cfg["password"]
    to_addr = (recipient or cfg["recipient"]).strip()
    timeout = float(cfg["timeout"])

    if not host or not user or not password or not to_addr:
        missing = [k for k, v in (("SMTP_HOST", host), ("SMTP_USER", user), ("SMTP_PASSWORD", password), ("ALERT_RECIPIENT_EMAIL", to_addr)) if not v]
        logger.warning("Alert email skipped; missing configuration: %s", ", ".join(missing))
        return {"sent": False, "reason": f"Missing configuration: {', '.join(missing)}"}

    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = user
    msg["To"] = to_addr
    msg.set_content(body)

    try:
        if port == 465:
            with smtplib.SMTP_SSL(host, port, timeout=timeout) as server:
                server.ehlo()
                server.login(user, password)
                server.send_message(msg)
        else:
            with smtplib.SMTP(host, port, timeout=timeout) as server:
                server.ehlo()
                server.starttls()
                server.ehlo()
                server.login(user, password)
                server.send_message(msg)
        logger.info("Alert email delivered to %s (subject=%r)", to_addr, subject)
        return {"sent": True, "recipient": to_addr, "host": host, "port": port}
    except Exception as exc:
        logger.error("Failed to send alert email via %s:%s (%s): %s", host, port, type(exc).__name__, exc)
        return {"sent": False, "reason": f"{type(exc).__name__}: {exc}"}
