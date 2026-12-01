import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _load(name):
    return json.loads((ROOT / "data" / name).read_text(encoding="utf-8"))


def test_us_catalog_shape_and_counts():
    us = _load("brokers.json")
    eu = _load("brokers_eu_uk.json")
    other = _load("brokers_out_of_scope.json")
    assert us["count"] == 1226
    assert eu["count"] == 117
    assert other["count"] == 5
    assert {row["scope"] for row in us["brokers"]} <= {"us", "global", "unspecified"}
    assert {row["scope"] for row in eu["brokers"]} == {"eu_uk"}
    eligible = [row for row in us["brokers"] if row["site_status"] == "live" and "@" in (row.get("email") or "")]
    assert len(eligible) == 887
    assert all(row["sources"] for row in us["brokers"][:20])
    assert (ROOT / "data" / "brokers.csv").is_file()


def test_readme_and_credits_name_the_source_repos():
    credits = (ROOT / "CREDITS.md").read_text(encoding="utf-8")
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    repos = (ROOT / "data" / "source_repos.txt").read_text(encoding="utf-8").split()
    assert len(repos) >= 9
    for repo in repos:
        assert repo in credits
    for heading in (
        "Quick start",
        "Why this exists / What we learned",
        "How long it takes, and why it's slow on purpose",
        "Same company, many websites",
        "Results so far",
        "Phone spam",
    ):
        assert heading in readme
    assert "1 listing removed, 7 still clear, 8 refused" in readme
    assert "nearly empty" in readme
    assert "was not measured" in readme
    assert "k7cfo/remove-your-data" in readme
    families = (ROOT / "docs" / "broker-families.md").read_text(encoding="utf-8")
    assert "https://x.com/Spokeo" in families
    assert "https://x.com/Whitepages" in families
    assert "Multiple websites, separate databases" in families
    assert "How the process is subverted" in families
    assert (ROOT / "docs" / "RESULTS.md").is_file()
    assert (ROOT / "docs" / "people-search-sites.md").is_file()
