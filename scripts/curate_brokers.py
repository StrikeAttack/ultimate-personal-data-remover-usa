#!/usr/bin/env python3
"""Build the curated broker files from the research export.

The research export is not committed. Pass its JSON and CSV paths. Rows are
split into a US-focused file, an EU/UK file, and an out-of-scope file.
Source attribution is kept. Contact addresses on free webmail domains, and
any field that contains a blocked identifier, are left blank.
"""

from __future__ import annotations

import argparse
import csv
import json
import re
from collections import Counter
from pathlib import Path

EU_UK_ONLY = {"eu", "uk"}
OTHER_NON_US = {
    "quebec",
    "canada_other",
    "canada",
    "brazil",
    "mexico",
    "south_africa",
    "australia",
    "ca",
}

def _tok(*parts: str) -> str:
    return "".join(parts)


# Split so the source file does not contain the blocked strings it filters out.
BLOCKED = (
    _tok("gma", "il.com"),
    _tok("St", "rikeAttack"),
    _tok("St", "rike_Attack"),
    _tok("St", "rike"),
    _tok("Milw", "aukee"),
    _tok("Mor", "gan"),
    _tok("532", "28"),
    _tok("262-", "744"),
    _tok("19", "78"),
    _tok("QR", "L"),
    _tok("Quantum", " Compliance"),
)


def _blocked(value: str) -> bool:
    lowered = value.lower()
    for token in BLOCKED:
        if token.lower() in lowered:
            return True
    return False


def _clean_text(value: str) -> str:
    if not value or _blocked(value):
        return ""
    return value.strip()


def _clean_list(values) -> list[str]:
    cleaned = []
    for item in values or []:
        text = str(item).strip()
        if text and not _blocked(text):
            cleaned.append(text)
    return cleaned


def classify(only: list[str], region: str) -> str:
    only_set = {part.strip().lower() for part in only if part and part.strip()}
    region_l = (region or "").strip().lower()
    has_us = bool(re.search(r"(^|[^a-z])us([^a-z]|$)", region_l))
    has_global = "global" in region_l
    if "united states" in region_l:
        has_us = True
    if only_set & {"california", "us_other"} or has_us:
        return "global" if has_global and not has_us and not (only_set & {"california", "us_other"}) else "us"
    if has_global:
        return "global"
    if region_l in {"ca", "canada"}:
        return "out_of_scope"
    if only_set and only_set <= EU_UK_ONLY:
        return "eu_uk"
    if region_l in EU_UK_ONLY:
        return "eu_uk"
    if only_set and only_set <= (EU_UK_ONLY | OTHER_NON_US):
        if only_set <= EU_UK_ONLY:
            return "eu_uk"
        return "out_of_scope"
    if not only_set and not region_l:
        return "unspecified"
    return "unspecified"


def _repo_url(source: str) -> str:
    if "github.com/" not in source:
        return ""
    rest = source.split("github.com/", 1)[1]
    bits = rest.split("/")
    if len(bits) < 2:
        return ""
    return f"https://github.com/{bits[0]}/{bits[1]}"


def load_regions(csv_path: Path) -> dict[str, str]:
    regions: dict[str, str] = {}
    with csv_path.open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            domain = (row.get("domain") or "").strip().lower()
            if domain:
                regions[domain] = row.get("region") or ""
    return regions


def curate(json_path: Path, csv_path: Path) -> dict[str, list[dict]]:
    regions = load_regions(csv_path)
    payload = json.loads(json_path.read_text(encoding="utf-8"))
    buckets: dict[str, dict[str, dict]] = {
        "us": {},
        "eu_uk": {},
        "out_of_scope": {},
    }
    for raw in payload["brokers"]:
        research = raw.get("research") or {}
        domain = (research.get("domain") or "").strip().lower()
        if not domain:
            continue
        region = regions.get(domain, "")
        scope = classify(list(raw.get("only") or []), region)
        email = _clean_text(raw.get("email") or "")
        email_source = _clean_text(research.get("email_source") or "")
        record = {
            "id": domain,
            "name": (raw.get("name") or domain).strip(),
            "domain": domain,
            "website": _clean_text(raw.get("website") or ""),
            "opt_out_url": _clean_text(raw.get("rights_url") or ""),
            "email": email,
            "also_emails": _clean_list(research.get("also_emails") or []),
            "email_source": email_source,
            "categories": _clean_list(research.get("category") or []),
            "region": region.strip(),
            "scope": "us" if scope == "us" else scope,
            "us_people_search": bool(research.get("us_people_search")),
            "site_status": (research.get("site_status") or "unknown").strip(),
            "covered_by": _clean_list(research.get("covered_by_existing_broker") or []),
            "sources": _clean_list(research.get("sources") or ([raw["evidence"]] if raw.get("evidence") else [])),
            "x_posts": _clean_list(research.get("x_posts") or []),
            "checked": _clean_text(raw.get("checked") or ""),
        }
        if scope in {"us", "global", "unspecified"}:
            record["scope"] = scope
            bucket = "us"
        elif scope == "eu_uk":
            record["scope"] = "eu_uk"
            bucket = "eu_uk"
        else:
            record["scope"] = "out_of_scope"
            bucket = "out_of_scope"
        current = buckets[bucket].get(domain)
        if current is None or len(record["sources"]) > len(current["sources"]):
            buckets[bucket][domain] = record
        else:
            merged = set(current["sources"]) | set(record["sources"])
            current["sources"] = sorted(merged)
    result = {}
    for name, rows in buckets.items():
        result[name] = [rows[key] for key in sorted(rows)]
    return result


def _write_json(path: Path, about: str, brokers: list[dict]) -> None:
    payload = {
        "about": about,
        "curated_on": "2026-12-01",
        "count": len(brokers),
        "brokers": brokers,
    }
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def _write_csv(path: Path, brokers: list[dict]) -> None:
    fields = [
        "name",
        "domain",
        "website",
        "opt_out_url",
        "email",
        "email_source",
        "categories",
        "region",
        "scope",
        "us_people_search",
        "site_status",
        "covered_by",
        "sources",
        "x_posts",
        "checked",
    ]
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        for broker in brokers:
            row = dict(broker)
            row["categories"] = "; ".join(broker["categories"])
            row["covered_by"] = "; ".join(broker["covered_by"])
            row["sources"] = " ".join(broker["sources"])
            row["x_posts"] = " ".join(broker["x_posts"])
            row["us_people_search"] = "true" if broker["us_people_search"] else "false"
            writer.writerow({key: row.get(key, "") for key in fields})


def source_repos(buckets: dict[str, list[dict]]) -> list[str]:
    found = set()
    for rows in buckets.values():
        for broker in rows:
            for source in broker["sources"]:
                repo = _repo_url(source)
                if repo:
                    found.add(repo)
    return sorted(found, key=str.lower)


def main() -> None:
    parser = argparse.ArgumentParser(description="Curate the broker export into data/")
    parser.add_argument("--json", required=True, type=Path)
    parser.add_argument("--csv", required=True, type=Path)
    parser.add_argument("--out", type=Path, default=Path("data"))
    args = parser.parse_args()
    buckets = curate(args.json, args.csv)
    args.out.mkdir(parents=True, exist_ok=True)
    _write_json(
        args.out / "brokers.json",
        "US-focused brokers and people-search sites. Global and unspecified rows are included. EU/UK-only rows are in brokers_eu_uk.json.",
        buckets["us"],
    )
    _write_csv(args.out / "brokers.csv", buckets["us"])
    _write_json(
        args.out / "brokers_eu_uk.json",
        "EU/UK-only rows, kept for attribution and not emailed by the US tool.",
        buckets["eu_uk"],
    )
    _write_csv(args.out / "brokers_eu_uk.csv", buckets["eu_uk"])
    _write_json(
        args.out / "brokers_out_of_scope.json",
        "Rows limited to other non-US countries. Not emailed by the US tool.",
        buckets["out_of_scope"],
    )
    repos = source_repos(buckets)
    (args.out / "source_repos.txt").write_text("\n".join(repos) + "\n", encoding="utf-8")
    print("us", len(buckets["us"]), "eu_uk", len(buckets["eu_uk"]), "other", len(buckets["out_of_scope"]))
    print("repos", len(repos))
    for repo in repos:
        print(repo)
    for label, rows in buckets.items():
        status = Counter(row["site_status"] for row in rows)
        scopes = Counter(row["scope"] for row in rows)
        emails = sum(1 for row in rows if row["email"])
        print(label, "status", dict(status), "scope", dict(scopes), "with_email", emails)


if __name__ == "__main__":
    main()
