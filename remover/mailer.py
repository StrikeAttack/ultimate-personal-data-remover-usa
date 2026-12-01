"""SMTP delivery. The password is never written to the send log."""

from __future__ import annotations

import smtplib
from dataclasses import dataclass
from email.message import EmailMessage

from remover.templates import render_letter


@dataclass
class SmtpSettings:
    host: str
    port: int
    username: str
    password: str
    from_addr: str
    starttls: bool = True


def build_message(settings: SmtpSettings, unit, person) -> EmailMessage:
    letter = render_letter(person, list(unit.brokers))
    message = EmailMessage()
    message["From"] = settings.from_addr
    message["To"] = unit.to
    message["Subject"] = letter.subject
    message.set_content(letter.body)
    return message


def send_smtp(settings: SmtpSettings, message: EmailMessage, smtp_factory=smtplib.SMTP) -> None:
    client = smtp_factory(settings.host, settings.port, timeout=60)
    try:
        client.ehlo()
        if settings.starttls:
            client.starttls()
            client.ehlo()
        if settings.username:
            client.login(settings.username, settings.password)
        client.send_message(message)
    finally:
        try:
            client.quit()
        except Exception:
            pass
