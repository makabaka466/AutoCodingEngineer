from pathlib import Path

from app.tools.protected_rules_loader import load_protected_rules, match_protected_rules


def test_protected_rules_default_level_is_normal(tmp_path: Path):
    rules_path = tmp_path / "rules.yaml"
    rules_path.write_text(
        "protected_rules:\n"
        "  - name: controller-protect\n"
        "    description: demo\n"
        "    patterns:\n"
        "      - '**/*controller.py'\n",
        encoding="utf-8",
    )

    rules = load_protected_rules(rules_path)

    assert rules[0].level == "normal"


def test_blocked_level_cannot_be_auto_modified(tmp_path: Path):
    rules_path = tmp_path / "rules.yaml"
    rules_path.write_text(
        "protected_rules:\n"
        "  - name: env-protect\n"
        "    level: blocked\n"
        "    description: demo\n"
        "    patterns:\n"
        "      - '.env'\n",
        encoding="utf-8",
    )

    rules = load_protected_rules(rules_path)
    matched = match_protected_rules(".env", "SECRET=1", rules)

    assert matched
    assert matched[0].level == "blocked"
