"""Guided first run. Personal answers stay in a gitignored config file."""

from __future__ import annotations

from pathlib import Path

from remover.config import Person, Settings, save_settings
from remover.copy import SMTP_HELP, full_explanation
from remover.states import parse_state
from remover.timeline import estimate, practical_note


def _ask(input_fn, output, prompt: str) -> str:
    del output
    answer = input_fn(prompt)
    if answer is None:
        raise EOFError
    return answer.strip()


def _ask_retry(input_fn, output, prompt: str, validate, default=None):
    while True:
        raw = _ask(input_fn, output, prompt)
        if not raw and default is not None:
            return default
        try:
            return validate(raw)
        except ValueError as exc:
            output(str(exc))


def run_wizard(
    *,
    input_fn,
    output,
    config_path: Path,
    eligible_brokers: int,
    secret_fn=None,
) -> int:
    """Explain, estimate, confirm, then save config. Returns 0 if the user stops."""
    output(full_explanation())
    output(
        "The default daily batch is 150 messages, with about 30 seconds between sends. "
        "Press Enter to keep 150, or type another number."
    )

    def _batch(raw: str) -> int:
        value = int(raw)
        if value < 1 or value > 500:
            raise ValueError("Use a daily batch from 1 to 500.")
        return value

    daily = _ask_retry(
        input_fn,
        output,
        "Daily batch size [150]: ",
        _batch,
        default=150,
    )
    paper = estimate(eligible_brokers, daily)
    output(paper.phrase)
    output(practical_note())
    output(
        "That estimate is from the eligible-broker count in this catalog divided by the daily batch you just chose. "
        "Sites that share one inbox are combined into a single letter, so the number of messages is lower than the broker count."
    )
    answer = _ask(input_fn, output, "Continue and save a local config? [y/N]: ")
    if answer.lower() not in {"y", "yes"}:
        output("Stopped. No config file was written.")
        return 0

    output(
        "The minimum is your full name, email, city, and state. "
        "Phone and street address are optional. A phone number is included in the letter only if you supply one, "
        "because some listings are matched on a phone number and a few forms text a code. "
        "A street address helps a broker tell you apart from someone else with the same name, and it also puts "
        "your address in the email. Leave either one blank to leave it out. "
        "This step does not ask for a date of birth, a Social Security number, or a government ID."
    )

    def _nonempty(raw: str) -> str:
        if len(raw.strip()) < 2:
            raise ValueError("Enter at least 2 characters.")
        return raw.strip()

    def _email(raw: str) -> str:
        if "@" not in raw or "." not in raw.split("@")[-1]:
            raise ValueError("Enter an email address like jane@example.com.")
        return raw.strip()

    name = _ask_retry(input_fn, output, "Full name: ", _nonempty)
    email = _ask_retry(input_fn, output, "Email: ", _email)
    city = _ask_retry(input_fn, output, "City: ", _nonempty)
    state = _ask_retry(input_fn, output, "State (name or code): ", parse_state)
    phone = _ask(input_fn, output, "Phone, optional (Enter to skip): ")
    street = _ask(input_fn, output, "Street address, optional (Enter to skip): ")

    output(SMTP_HELP)
    setup = _ask(input_fn, output, "Configure SMTP now? [y/N]: ")
    host = ""
    port = 587
    username = ""
    from_addr = ""
    password = ""
    if setup.lower() in {"y", "yes"}:
        host = _ask_retry(input_fn, output, "SMTP host (example: smtp.example.com): ", _nonempty)
        port = _ask_retry(input_fn, output, "SMTP port [587]: ", lambda raw: int(raw), default=587)
        username = _ask_retry(input_fn, output, "SMTP username: ", _email)
        from_addr = _ask(input_fn, output, f"From address [{username}]: ") or username
        store = _ask(input_fn, output, "Store the app password in config.toml? [y/N]: ")
        if store.lower() in {"y", "yes"}:
            reader = secret_fn or input_fn
            output("App password (stored only in the local config file): ")
            password = (reader("App password: ") or "").strip()
            if not password:
                output("No password entered. Set REMOVER_SMTP_PASSWORD before sending.")
        else:
            output("Leave the password unset here and export REMOVER_SMTP_PASSWORD before sending.")

    settings = Settings(
        person=Person(
            full_name=name,
            email=email,
            city=city,
            state=state,
            phone=phone,
            street_address=street,
        ),
        smtp_host=host,
        smtp_port=port,
        smtp_username=username,
        smtp_from=from_addr or email,
        smtp_password=password,
        daily_batch_size=daily,
    )
    save_settings(config_path, settings)
    output(f"Saved {config_path}. It is gitignored.")
    output("Next: python3 -m remover preview")
    output("Then: python3 -m remover send --dry-run")
    output("Then: python3 -m remover send")
    output("People-search forms: python3 -m remover guide")
    return 0
