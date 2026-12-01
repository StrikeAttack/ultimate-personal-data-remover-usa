"""The checkout must not contain the blocked identifier strings."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def _t(*parts: str) -> str:
    return "".join(parts)


# Pieces stay split so this file does not contain the tokens it searches for.
TOKENS = [
    _t("gma", "il.com"),
    _t("St", "rike"),
    _t("St", "rikeAttack"),
    _t("St", "rike_Attack"),
    _t("Milw", "aukee"),
    _t("Mor", "gan"),
    _t("532", "28"),
    _t("262-", "744"),
    _t("19", "78"),
    _t("QR", "L"),
    _t("Quantum", " Compliance"),
]


def test_repo_has_no_blocked_identifiers():
    hits = []
    for path in ROOT.rglob("*"):
        if not path.is_file():
            continue
        if any(part in {".git", ".pytest_cache", "__pycache__", ".venv"} for part in path.parts):
            continue
        text = path.read_text(encoding="utf-8", errors="ignore")
        lowered = text.lower()
        for token in TOKENS:
            if token.lower() in lowered:
                hits.append(f"{path.relative_to(ROOT)}: {token}")
    assert hits == []
