from pathlib import Path

from app.core.models.test_models import TestCommand
from app.tools.process_runner import ProcessRunner


def test_process_runner_executes_safe_command_and_persists_logs(tmp_path: Path):
    (tmp_path / "test_demo.py").write_text("def test_demo():\n    assert True\n", encoding="utf-8")

    command = TestCommand(
        name="pytest",
        command=["python", "-m", "pytest", "-v"],
        cwd=str(tmp_path),
        reason="run pytest",
        timeout_seconds=30,
    )

    result = ProcessRunner(project_path=tmp_path).run(command)

    assert result.passed is True
    assert result.exit_code == 0
    assert result.stdout_path
    assert Path(result.stdout_path).exists()
    assert result.log_index_path
    assert Path(result.log_index_path).exists()


def test_process_runner_captures_failure_exit_code(tmp_path: Path):
    (tmp_path / "bad_style.py").write_text("import os\n", encoding="utf-8")
    (tmp_path / "pyproject.toml").write_text("[project]\nname='demo'\n", encoding="utf-8")

    command = TestCommand(
        name="ruff",
        command=["python", "-m", "ruff", "check", "."],
        cwd=str(tmp_path),
        reason="run ruff",
        timeout_seconds=30,
    )

    result = ProcessRunner(project_path=tmp_path).run(command)

    assert result.passed is False
    assert result.exit_code != 0
    assert result.failure_category == "lint_failed"


def test_process_runner_marks_timeout(tmp_path: Path):
    (tmp_path / "test_demo.py").write_text(
        "import time\n\ndef test_demo():\n    time.sleep(2)\n    assert True\n",
        encoding="utf-8",
    )

    command = TestCommand(
        name="pytest",
        command=["python", "-m", "pytest", "-v"],
        cwd=str(tmp_path),
        reason="run pytest",
        timeout_seconds=1,
    )

    result = ProcessRunner(project_path=tmp_path).run(command)

    assert result.timed_out is True
    assert result.passed is False
    assert result.failure_category == "timeout"
