"""Load the curated broker catalog."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path


def repo_root() -> Path:
    here = Path(__file__).resolve().parent
    candidate = here.parent
    if (candidate / "data" / "brokers.json").is_file():
        return candidate
    raise SystemExit("data/brokers.json was not found. Run this from a checkout of the repository.")


def load_brokers(path: Path | None = None) -> list[dict]:
    catalog = path or (repo_root() / "data" / "brokers.json")
    payload = json.loads(catalog.read_text(encoding="utf-8"))
    return list(payload["brokers"])


def is_sendable(broker: dict) -> bool:
    email = (broker.get("email") or "").strip()
    if "@" not in email or email.startswith("@") or email.endswith("@"):
        return False
    if broker.get("site_status") != "live":
        return False
    return broker.get("scope") in {"us", "global", "unspecified"}


@dataclass(frozen=True)
class SendUnit:
    id: str
    to: str
    brokers: tuple[dict, ...]

    @property
    def domains(self) -> tuple[str, ...]:
        return tuple(broker["domain"] for broker in self.brokers)


def send_units(brokers: list[dict]) -> list[SendUnit]:
    grouped: dict[str, list[dict]] = {}
    for broker in brokers:
        if not is_sendable(broker):
            continue
        key = broker["email"].strip().lower()
        grouped.setdefault(key, []).append(broker)
    units: list[SendUnit] = []
    for key in sorted(grouped):
        members = tuple(sorted(grouped[key], key=lambda item: item["domain"]))
        units.append(SendUnit(id=key, to=members[0]["email"].strip(), brokers=members))
    return units
