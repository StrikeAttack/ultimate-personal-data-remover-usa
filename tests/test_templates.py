from remover.config import Person
from remover.states import LAWS, law_for
from remover.templates import render_letter


def _person(state, phone="", street=""):
    return Person("Jane Doe", "jane@example.com", "Springfield", state, phone, street)


def _broker():
    return {"name": "Example Broker", "domain": "example.com", "opt_out_url": "https://example.com/opt-out", "email": "privacy@example.com"}


def test_california_letter_cites_the_statute():
    letter = render_letter(_person("CA"), [_broker()])
    assert letter.strong
    assert "CCPA/CPRA" == letter.law_short
    assert "1798.100" in letter.body
    assert "delete" in letter.body.lower()
    assert "Date of birth:" not in letter.body
    assert "Social Security number:" not in letter.body


def test_wisconsin_letter_is_a_polite_request():
    letter = render_letter(_person("WI"), [_broker()])
    assert not letter.strong
    assert letter.law_short == ""
    assert "courtesy" in letter.body
    assert "1798.100" not in letter.body
    assert "§" not in letter.body
    assert "CCPA" not in letter.body
    assert "Wisconsin" in letter.body


def test_every_comprehensive_state_is_strong_and_florida_is_not():
    broker = [_broker()]
    for code in LAWS:
        letter = render_letter(_person(code), broker)
        assert letter.strong, code
        assert law_for(code).citation in letter.body
    for code in ("WI", "FL", "OH", "NY"):
        assert not render_letter(_person(code), broker).strong


def test_optional_fields_appear_only_when_set():
    bare = render_letter(_person("CA"), [_broker()]).body
    assert "Phone:" not in bare
    assert "Street address:" not in bare
    full = render_letter(_person("CA", "555-0100", "1 Example Street"), [_broker()]).body
    assert "555-0100" in full
    assert "1 Example Street" in full


def test_grouped_brokers_are_named_once():
    letter = render_letter(
        _person("TX"),
        [
            {"name": "Alpha", "domain": "a.example", "opt_out_url": "", "email": "p@example.com"},
            {"name": "Beta", "domain": "b.example", "opt_out_url": "https://b.example/opt-out", "email": "p@example.com"},
        ],
    )
    assert "Alpha" in letter.body and "Beta" in letter.body
    assert "https://b.example/opt-out" in letter.body
    assert "541.001" in letter.body
