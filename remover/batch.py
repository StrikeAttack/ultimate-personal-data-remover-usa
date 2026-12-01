"""Choose a daily batch and send it with a delay, one backoff, and a hard stop."""

from __future__ import annotations

from dataclasses import dataclass


RATE_CODES = {421, 450, 451, 452, 454}
RATE_TEXT = ("rate limit", "rate-limit", "too many", "try again", "quota", "4.7.0", "temporar", "slow down")


@dataclass
class Outcome:
    unit_id: str
    status: str
    error: str = ""
    domains: tuple[str, ...] = ()


def is_rate_limited(exc: BaseException) -> bool:
    if getattr(exc, "rate_limited", False):
        return True
    code = getattr(exc, "smtp_code", None)
    if code in RATE_CODES:
        return True
    text = str(exc).lower()
    return any(marker in text for marker in RATE_TEXT)


def unit_state(unit, progress: dict) -> str:
    rows = progress.get("brokers", {})
    statuses = [rows.get(domain, {}).get("status", "pending") for domain in unit.domains]
    if any(status == "sent" for status in statuses):
        return "sent"
    if any(status == "error" for status in statuses):
        return "error"
    if any(status == "bounced" for status in statuses):
        return "bounced"
    if any(status in {"skipped", "manual"} for status in statuses) and not any(status == "pending" for status in statuses):
        return statuses[0]
    return "pending"


def count_sent_on(progress: dict, day: str) -> int:
    seen = set()
    for row in progress.get("brokers", {}).values():
        if row.get("status") == "sent" and row.get("sent_on") == day:
            seen.add((row.get("to") or "").lower())
    return len(seen)


def select_batch(units, progress: dict, *, daily_limit: int, sent_today: int) -> list:
    room = max(0, daily_limit - sent_today)
    chosen = []
    for unit in units:
        if len(chosen) >= room:
            break
        if unit_state(unit, progress) == "pending":
            chosen.append(unit)
    return chosen


def run_batch(
    units,
    send_one,
    *,
    delay_seconds: float,
    backoff_seconds: float,
    sleeper,
    stop_on_error: bool = True,
    max_rate_retries: int = 1,
    on_each=None,
) -> list[Outcome]:
    outcomes: list[Outcome] = []
    for index, unit in enumerate(units):
        if index and delay_seconds:
            sleeper(delay_seconds)
        attempt = 0
        while True:
            try:
                send_one(unit)
                outcome = Outcome(unit.id, "sent", domains=unit.domains)
                break
            except Exception as exc:
                if is_rate_limited(exc) and attempt < max_rate_retries:
                    attempt += 1
                    if backoff_seconds:
                        sleeper(backoff_seconds)
                    continue
                outcome = Outcome(unit.id, "error", str(exc), unit.domains)
                outcomes.append(outcome)
                if on_each:
                    on_each(outcome)
                if stop_on_error:
                    return outcomes
                outcome = None
                break
        if outcome is not None and outcome.status == "sent":
            outcomes.append(outcome)
            if on_each:
                on_each(outcome)
    return outcomes
