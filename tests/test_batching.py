from remover.batch import count_sent_on, is_rate_limited, run_batch, select_batch
from remover.brokers import SendUnit, send_units


def _unit(address, *domains):
    brokers = tuple(
        {"name": domain, "domain": domain, "email": address, "opt_out_url": "", "site_status": "live", "scope": "us"}
        for domain in domains
    )
    return SendUnit(address.lower(), address, brokers)


def test_shared_inbox_is_one_send_unit():
    brokers = [
        {"name": "A", "domain": "a.example", "email": "Privacy@Example.com", "site_status": "live", "scope": "us"},
        {"name": "B", "domain": "b.example", "email": "privacy@example.com", "site_status": "live", "scope": "us"},
        {"name": "C", "domain": "c.example", "email": "", "site_status": "live", "scope": "us"},
        {"name": "D", "domain": "d.example", "email": "d@example.com", "site_status": "dead", "scope": "us"},
    ]
    units = send_units(brokers)
    assert len(units) == 1
    assert units[0].domains == ("a.example", "b.example")


def test_daily_cap_and_resume_skip_sent_rows():
    units = [_unit(f"p{i}@example.com", f"{i}.example") for i in range(5)]
    progress = {"brokers": {"0.example": {"status": "sent", "to": "p0@example.com", "sent_on": "2026-12-01"}}}
    chosen = select_batch(units, progress, daily_limit=2, sent_today=0)
    assert [unit.id for unit in chosen] == ["p1@example.com", "p2@example.com"]
    assert count_sent_on(progress, "2026-12-01") == 1
    assert select_batch(units, progress, daily_limit=2, sent_today=2) == []


def test_stop_on_first_error_and_delay_between_sends():
    units = [_unit("a@example.com", "a.example"), _unit("b@example.com", "b.example"), _unit("c@example.com", "c.example")]
    sleeps = []
    sent = []

    def send_one(unit):
        if unit.id.startswith("b"):
            raise RuntimeError("550 user unknown")
        sent.append(unit.id)

    outcomes = run_batch(
        units,
        send_one,
        delay_seconds=30,
        backoff_seconds=180,
        sleeper=sleeps.append,
        stop_on_error=True,
    )
    assert [item.status for item in outcomes] == ["sent", "error"]
    assert sent == ["a@example.com"]
    assert sleeps == [30]


def test_rate_limit_backs_off_once_then_stops():
    units = [_unit("a@example.com", "a.example"), _unit("b@example.com", "b.example")]
    sleeps = []
    calls = []

    class Rate(Exception):
        smtp_code = 421

    def send_one(unit):
        calls.append(unit.id)
        raise Rate("try again later")

    outcomes = run_batch(
        units,
        send_one,
        delay_seconds=10,
        backoff_seconds=50,
        sleeper=sleeps.append,
        max_rate_retries=1,
    )
    assert calls == ["a@example.com", "a@example.com"]
    assert sleeps == [50]
    assert outcomes[0].status == "error"
    assert len(outcomes) == 1
    assert is_rate_limited(Rate("quota"))


def test_dry_run_callback_can_skip_persistence():
    saved = []
    units = [_unit("a@example.com", "a.example")]

    def send_one(unit):
        return None

    run_batch(units, send_one, delay_seconds=0, backoff_seconds=0, sleeper=lambda _s: None, on_each=saved.append)
    assert saved[0].status == "sent"
