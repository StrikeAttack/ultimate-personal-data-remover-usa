from pathlib import Path

from remover.cli import _cmd_send
from remover.config import Person, Settings


def test_dry_run_does_not_write_state(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    brokers = [
        {
            "name": "Example Broker",
            "domain": "example.com",
            "email": "privacy@example.com",
            "opt_out_url": "https://example.com/opt-out",
            "site_status": "live",
            "scope": "us",
        }
    ]
    settings = Settings(person=Person("Jane Doe", "jane@example.com", "Springfield", "OH"))
    code = _cmd_send(settings, brokers, dry_run=True, limit=None)
    assert code == 0
    assert not Path("state").exists()
    assert not Path("logs").exists()
