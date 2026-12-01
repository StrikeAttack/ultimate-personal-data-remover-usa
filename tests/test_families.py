from pathlib import Path

from remover.families import format_guide, handle_link, load_families, work_items

ROOT = Path(__file__).resolve().parents[1]
ALLOWED = {
    "Intelius",
    "TruthFinder",
    "BeenVerified",
    "Spokeo",
    "peoplefinders",
    "Whitepages",
    "theltvco",
    "PeopleLooker",
    "useownerly",
    "UseNeighborWho",
    "Bumperdotcom",
    "PeopleSmart",
    "numberguru",
    "classmates",
    "familytreenow",
}


def test_peopleconnect_is_one_item_and_mta_is_separate():
    families, _others = load_families(ROOT / "data" / "families.json")
    items = work_items(families)
    people = [item for item in items if item.parent == "PeopleConnect"]
    assert len(people) == 1 and not people[0].separate
    names = " ".join(site.name for site in people[0].sites)
    assert "TruthFinder" in names and "Instant Checkmate" in names and "US Search" in names
    tornado = [item for item in items if item.parent.startswith("Mississippi")]
    assert len(tornado) >= 8
    assert all(item.separate for item in tornado)
    assert {item.title for item in tornado} >= {"FastPeopleSearch", "USPhonebook", "Search People FREE"}


def test_handles_are_only_confirmed_accounts():
    families, others = load_families(ROOT / "data" / "families.json")
    handles = []
    for family in families:
        handles.append(family.x_handle)
        for site in family.sites:
            handles.append(site.x_handle)
            assert "x_handle" in site.__dict__
    for site in others:
        handles.append(site.x_handle)
    for handle in handles:
        assert handle == "" or handle in ALLOWED
    assert handle_link("Spokeo") == "https://x.com/Spokeo"
    assert handle_link("") == ""
    text = format_guide(families, others)
    assert "https://x.com/Intelius" in text
    assert "https://x.com/BeenVerified" in text
    assert "separate request per site" in text
