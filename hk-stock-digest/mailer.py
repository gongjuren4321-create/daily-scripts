"""
SMTP 邮件发送
"""
from __future__ import annotations

import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from datetime import datetime


def send_email(
    html_body: str,
    subject: str,
    sender: str,
    password: str,
    recipients: list[str],
    smtp_host: str = "smtp.gmail.com",
    smtp_port: int = 587,
) -> None:
    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = sender
    msg["To"] = ", ".join(recipients)
    msg.attach(MIMEText(html_body, "html", "utf-8"))

    with smtplib.SMTP(smtp_host, smtp_port) as server:
        server.ehlo()
        server.starttls()
        server.login(sender, password)
        server.sendmail(sender, recipients, msg.as_string())


def build_subject(date: datetime | None = None) -> str:
    d = date or datetime.now()
    return f"港股日报｜{d.strftime('%Y-%m-%d')}"
