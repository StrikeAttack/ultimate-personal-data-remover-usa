"""Group people-search opt-outs by parent company."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class Site:
    name: str
    domains: list[str]
    opt_out_url: str
    x_handle: str
    parent: str
    note: str = ""


@dataclass
class Family:
    id: str
    name: str
    x_handle: str
    suppression: str
    opt_out_url: str
    note: str
    sites: list[Site] = field(default_factory=list)


@dataclass
class WorkItem:
    parent: str
    parent_handle: str
    separate: bool
    title: str
    sites: list[Site]
    url: str
    note: str

    @property
    def key(self) -> str:
        if self.separate and self.sites:
            domain = self.sites[0].domains[0] if self.sites[0].domains else self.sites[0].name
            return domain
        return "family:" + self.parent


def load_families(path: Path) -> tuple[list[Family], list[Site]]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    families: list[Family] = []
    for raw in payload["families"]:
        sites = [
            Site(
                name=site["name"],
                domains=list(site.get("domains") or []),
                opt_out_url=site.get("opt_out_url") or "",
                x_handle=site.get("x_handle") or "",
                parent=raw["name"],
            )
            for site in raw["sites"]
        ]
        families.append(
            Family(
                id=raw["id"],
                name=raw["name"],
                x_handle=raw.get("x_handle") or "",
                suppression=raw["suppression"],
                opt_out_url=raw.get("opt_out_url") or "",
                note=raw.get("note") or "",
                sites=sites,
            )
        )
    others = [
        Site(
            name=site["name"],
            domains=list(site.get("domains") or []),
            opt_out_url=site.get("opt_out_url") or "",
            x_handle=site.get("x_handle") or "",
            parent="",
            note=site.get("note") or "",
        )
        for site in payload.get("other_brands") or []
    ]
    return families, others


def work_items(families: list[Family]) -> list[WorkItem]:
    """One checklist row per shared suppression, or one row per site when separate."""
    items: list[WorkItem] = []
    for family in families:
        shared = family.suppression in {"shared", "single"}
        if shared:
            url = family.opt_out_url or next((site.opt_out_url for site in family.sites if site.opt_out_url), "")
            items.append(
                WorkItem(
                    parent=family.name,
                    parent_handle=family.x_handle,
                    separate=False,
                    title=family.name,
                    sites=list(family.sites),
                    url=url,
                    note=family.note,
                )
            )
            continue
        for site in family.sites:
            items.append(
                WorkItem(
                    parent=family.name,
                    parent_handle=family.x_handle,
                    separate=True,
                    title=site.name,
                    sites=[site],
                    url=site.opt_out_url,
                    note=family.note,
                )
            )
    return items


def handle_link(handle: str) -> str:
    handle = (handle or "").strip().lstrip("@")
    if not handle:
        return ""
    return f"https://x.com/{handle}"


def format_guide(families: list[Family], others: list[Site]) -> str:
    lines = [
        "Same company, many websites",
        "",
        "File the shared suppression once, then re-check every brand. Separate families need one request per site.",
        "Handles are linked only where an official account was confirmed. A blank handle was not guessed.",
        "",
    ]
    for family in families:
        mode = "one suppression, then re-check each brand" if family.suppression != "separate" else "separate request per site"
        parent_x = f" {handle_link(family.x_handle)}" if family.x_handle else ""
        lines.append(f"{family.name} — {mode}{parent_x}")
        lines.append(f"  {family.note}")
        for site in family.sites:
            link = handle_link(site.x_handle)
            extra = f"  {link}" if link else ""
            url = site.opt_out_url or "(use the site's own privacy or opt-out link)"
            lines.append(f"  - {site.name}: {url}{extra}")
        lines.append("")
    if others:
        lines.append("Other people-search sites")
        for site in others:
            link = f"  {handle_link(site.x_handle)}" if site.x_handle else ""
            lines.append(f"  - {site.name}: {site.opt_out_url}{link}")
            if site.note:
                lines.append(f"    {site.note}")
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"
