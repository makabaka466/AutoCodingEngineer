from pathlib import Path

from app.core.models.test_models import TestCommand, TestPlan
from app.modules.test_runner.service import TestRunnerService


def test_test_runner_fails_when_required_command_fails(tmp_path: Path):
    (tmp_path / "bad_style.py").write_text("import os\n", encoding="utf-8")
    (tmp_path / "pyproject.toml").write_text("[project]\nname='demo'\n", encoding="utf-8")

    plan = TestPlan(
        commands=[
            TestCommand(
                name="ruff",
                command=["python", "-m", "ruff", "check", "."],
                cwd=str(tmp_path),
                reason="required ruff",
            )
        ]
    )

    result = TestRunnerService(project_path=tmp_path).run(plan)

    assert result.passed is False
    assert result.failed_commands == 1
    assert result.results[0].failure_category == "lint_failed"


def test_test_runner_records_warning_for_optional_failure(tmp_path: Path):
    (tmp_path / "test_demo.py").write_text("def test_demo():\n    assert True\n", encoding="utf-8")
    (tmp_path / "pyproject.toml").write_text("[project]\nname='demo'\n", encoding="utf-8")
    (tmp_path / "bad_style.py").write_text("import os\n", encoding="utf-8")

    plan = TestPlan(
        commands=[
            TestCommand(
                name="pytest",
                command=["python", "-m", "pytest", "-v"],
                cwd=str(tmp_path),
                reason="required pytest",
                required=True,
            ),
            TestCommand(
                name="ruff",
                command=["python", "-m", "ruff", "check", "."],
                cwd=str(tmp_path),
                reason="optional lint",
                required=False,
            ),
        ]
    )

    result = TestRunnerService(project_path=tmp_path).run(plan)

    assert result.passed is True
    assert result.warnings
