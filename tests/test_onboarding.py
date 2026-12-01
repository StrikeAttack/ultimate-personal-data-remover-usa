from pathlib import Path

from remover.copy import full_explanation
from remover.onboard import run_wizard


class Script:
    def __init__(self, answers):
        self.answers = list(answers)
        self.prompts = []
        self.output = []

    def read(self, prompt):
        self.prompts.append(prompt)
        if not self.answers:
            raise EOFError(prompt)
        return self.answers.pop(0)

    def write(self, *args):
        self.output.append(" ".join(str(arg) for arg in args))


def test_explanation_covers_the_required_warnings():
    text = full_explanation()
    for phrase in (
        "throttled daily batches",
        "about 44",
        "272,000",
        "66,000",
        "PeopleConnect",
        "Mississippi Tornado Alley",
        "Wisconsin",
        "72 hours",
        "15 minutes",
        "24 hours",
        "Social Security",
        "government ID",
        "date of birth",
        "Gmail",
        "2 to 4 weeks",
        "45 days",
        "90",
        "1 to 3 months",
        "weekly",
        "slow on purpose",
        "captcha",
        "nearly empty",
        "was not measured",
        "privacy.ca.gov/drop",
        "1 listing was removed",
        "7 were still clear",
        "8 refused",
    ):
        assert phrase in text, phrase
    assert "percentage reduction" not in text or "not a percentage" in text


def test_decline_writes_nothing(tmp_path):
    script = Script(["", "n"])
    path = tmp_path / "config.toml"
    code = run_wizard(
        input_fn=script.read,
        output=script.write,
        config_path=path,
        eligible_brokers=1200,
    )
    assert code == 0
    assert not path.exists()
    blob = "\n".join(script.output)
    assert "8 to 9" in blob
    assert script.prompts[0].startswith("Daily batch")
    continue_at = script.prompts.index("Continue and save a local config? [y/N]: ")
    assert continue_at == 1


def test_accept_saves_config_without_dob_or_ssn(tmp_path):
    script = Script(
        [
            "40",
            "y",
            "Jane Doe",
            "jane@example.com",
            "Springfield",
            "OH",
            "",
            "",
            "n",
        ]
    )
    path = tmp_path / "config.toml"
    run_wizard(input_fn=script.read, output=script.write, config_path=path, eligible_brokers=887)
    text = path.read_text()
    assert 'full_name = "Jane Doe"' in text
    assert 'state = "OH"' in text
    assert "date_of_birth" not in text
    assert "ssn" not in text.lower()
    assert path.stat().st_mode & 0o777 == 0o600
    asked = "\n".join(script.prompts).lower()
    assert "date of birth" not in asked
    assert "social security" not in asked
    assert "40 eligible brokers" in "\n".join(script.output) or "887 eligible brokers" in "\n".join(script.output)
