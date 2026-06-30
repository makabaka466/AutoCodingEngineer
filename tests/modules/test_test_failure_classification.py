from pathlib import Path

from app.core.models.test_models import TestCommand, TestPlan
from app.modules.test_runner.service import TestRunnerService


def test_test_runner_classifies_lint_failure(tmp_path: Path):
    (tmp_path / "pyproject.toml").write_text("[project]\nname='demo'\n", encoding="utf-8")
    (tmp_path / "bad_style.py").write_text("import os\n", encoding="utf-8")

    plan = TestPlan(
        commands=[
            TestCommand(
                name="ruff",
                command=["python", "-m", "ruff", "check", "."],
                cwd=str(tmp_path),
                reason="lint check",
            )
        ]
    )

    result = TestRunnerService(project_path=tmp_path).run(plan)

    assert result.results[0].failure_category == "lint_failed"


def test_test_runner_classifies_guard_blocked(tmp_path: Path):
    plan = TestPlan(
        commands=[
            TestCommand(
                name="danger",
                command=["rm", "-rf", "."],
                cwd=str(tmp_path),
                reason="blocked command",
            )
        ]
    )

    result = TestRunnerService(project_path=tmp_path).run(plan)

    assert result.results[0].failure_category == "guard_blocked"
