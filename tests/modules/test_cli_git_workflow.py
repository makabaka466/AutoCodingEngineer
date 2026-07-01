from __future__ import annotations

import subprocess
from pathlib import Path

from typer.testing import CliRunner

from app.cli import app


def _run_git(repo_path: Path, *args: str) -> None:
    subprocess.run(
        ["git", *args],
        cwd=repo_path,
        capture_output=True,
        text=True,
        check=True,
    )


def _init_git_repo(repo_path: Path) -> None:
    _run_git(repo_path, "init")
    _run_git(repo_path, "config", "user.name", "Codex Test")
    _run_git(repo_path, "config", "user.email", "codex-test@example.com")


def test_cli_mode_git_workflow_runs_dry_run(tmp_path: Path) -> None:
    _init_git_repo(tmp_path)
    tracked_file = tmp_path / "tracked.txt"
    tracked_file.write_text("base\n", encoding="utf-8")
    _run_git(tmp_path, "add", "tracked.txt")
    _run_git(tmp_path, "commit", "-m", "init")
    tracked_file.write_text("base\nchanged\n", encoding="utf-8")

    result = CliRunner().invoke(
        app,
        [
            "--project-path",
            str(tmp_path),
            "--mode",
            "git-workflow",
            "--task",
            "Fix tracked file regression",
        ],
    )

    assert result.exit_code == 0
    assert "Git workflow completed." in result.stdout


def test_cli_mode_git_workflow_requires_git_yes_for_commit(tmp_path: Path) -> None:
    _init_git_repo(tmp_path)
    tracked_file = tmp_path / "tracked.txt"
    tracked_file.write_text("base\n", encoding="utf-8")
    _run_git(tmp_path, "add", "tracked.txt")
    _run_git(tmp_path, "commit", "-m", "init")
    tracked_file.write_text("base\nchanged\n", encoding="utf-8")

    result = CliRunner().invoke(
        app,
        [
            "--project-path",
            str(tmp_path),
            "--mode",
            "git-workflow",
            "--task",
            "Fix tracked file regression",
            "--git-commit",
        ],
    )

    assert result.exit_code != 0
    assert "git-workflow commit requires --git-yes" in result.stdout
