"""Local config. The file is gitignored and written mode 0600."""

from __future__ import annotations

import os
import tomllib
from dataclasses import dataclass
from pathlib import Path


@dataclass
class Person:
    full_name: str
    email: str
    city: str
    state: str
    phone: str = ""
    street_address: str = ""


@dataclass
class Settings:
    person: Person
    smtp_host: str = ""
    smtp_port: int = 587
    smtp_username: str = ""
    smtp_from: str = ""
    smtp_starttls: bool = True
    password_env: str = "REMOVER_SMTP_PASSWORD"
    smtp_password: str = ""
    daily_batch_size: int = 150
    delay_seconds: float = 30
    backoff_seconds: float = 180
    stop_on_error: bool = True

    def password(self) -> str:
        return os.environ.get(self.password_env, "") or self.smtp_password


def config_path(explicit: Path | None = None) -> Path:
    if explicit:
        return explicit
    override = os.environ.get("REMOVER_CONFIG")
    if override:
        return Path(override)
    return Path("config.toml")


def load_settings(path: Path) -> Settings:
    data = tomllib.loads(path.read_text(encoding="utf-8"))
    person = data.get("person") or {}
    smtp = data.get("smtp") or {}
    sending = data.get("sending") or {}
    return Settings(
        person=Person(
            full_name=person.get("full_name", ""),
            email=person.get("email", ""),
            city=person.get("city", ""),
            state=str(person.get("state", "")).upper(),
            phone=person.get("phone", "") or "",
            street_address=person.get("street_address", "") or "",
        ),
        smtp_host=smtp.get("host", "") or "",
        smtp_port=int(smtp.get("port", 587)),
        smtp_username=smtp.get("username", "") or "",
        smtp_from=smtp.get("from_addr", "") or "",
        smtp_starttls=bool(smtp.get("starttls", True)),
        password_env=smtp.get("password_env", "REMOVER_SMTP_PASSWORD") or "REMOVER_SMTP_PASSWORD",
        smtp_password=smtp.get("password", "") or "",
        daily_batch_size=int(sending.get("daily_batch_size", 150)),
        delay_seconds=float(sending.get("delay_seconds", 30)),
        backoff_seconds=float(sending.get("backoff_seconds", 180)),
        stop_on_error=bool(sending.get("stop_on_error", True)),
    )


def save_settings(path: Path, settings: Settings) -> None:
    password_line = f'password = "{_toml(settings.smtp_password)}"\n' if settings.smtp_password else ""
    text = (
        "[person]\n"
        f'full_name = "{_toml(settings.person.full_name)}"\n'
        f'email = "{_toml(settings.person.email)}"\n'
        f'city = "{_toml(settings.person.city)}"\n'
        f'state = "{_toml(settings.person.state)}"\n'
        f'phone = "{_toml(settings.person.phone)}"\n'
        f'street_address = "{_toml(settings.person.street_address)}"\n'
        "\n[smtp]\n"
        f'host = "{_toml(settings.smtp_host)}"\n'
        f"port = {int(settings.smtp_port)}\n"
        f'username = "{_toml(settings.smtp_username)}"\n'
        f'from_addr = "{_toml(settings.smtp_from)}"\n'
        f"starttls = {'true' if settings.smtp_starttls else 'false'}\n"
        f'password_env = "{_toml(settings.password_env)}"\n'
        f"{password_line}"
        "\n[sending]\n"
        f"daily_batch_size = {int(settings.daily_batch_size)}\n"
        f"delay_seconds = {settings.delay_seconds}\n"
        f"backoff_seconds = {settings.backoff_seconds}\n"
        f"stop_on_error = {'true' if settings.stop_on_error else 'false'}\n"
    )
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    path.chmod(0o600)


def _toml(value: str) -> str:
    return (value or "").replace("\\", "\\\\").replace('"', '\\"')
