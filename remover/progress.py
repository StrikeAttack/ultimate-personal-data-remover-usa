"""Resumable local state. Gitignored."""

from __future__ import annotations

import json
from pathlib import Path


def empty_state() -> dict:
    return {"version": 1, "brokers": {}}


def load_state(path: Path) -> dict:
    if not path.is_file():
        return empty_state()
    data = json.loads(path.read_text(encoding="utf-8"))
    data.setdefault("version", 1)
    data.setdefault("brokers", {})
    return data


def save_state(path: Path, state: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")


def mark(state: dict, domains, *, status: str, to: str = "", sent_on: str = "", error: str = "") -> None:
    for domain in domains:
        state["brokers"][domain] = {
            "status": status,
            "to": to,
            "sent_on": sent_on,
            "error": error,
        }


def append_log(path: Path, row: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(row, ensure_ascii=False) + "\n")
