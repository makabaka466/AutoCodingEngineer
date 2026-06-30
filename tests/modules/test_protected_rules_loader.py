from pathlib import Path

from app.tools.protected_rules_loader import load_protected_rules


def test_load_protected_rules_from_yaml(tmp_path: Path):
    rules_path = tmp_path / "protected_rules.yaml"
    rules_path.write_text(
        "protected_rules:\n"
        "  - name: test\n"
        "    description: demo\n"
        "    patterns:\n"
        "      - '**/*.py'\n",
        encoding="utf-8",
    )

    rules = load_protected_rules(rules_path)

    assert rules
    assert rules[0].name == "test"


def test_load_protected_rules_falls_back_when_file_missing(tmp_path: Path):
    rules = load_protected_rules(tmp_path / "missing.yaml")

    assert rules
