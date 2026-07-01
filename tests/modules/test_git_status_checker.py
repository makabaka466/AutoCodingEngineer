from __future__ import annotations

import subprocess
from pathlib import Path

from app.modules.git_status_checker.service import GitStatusCheckerService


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


def test_git_status_checker_blocks_non_git_repo(tmp_path: Path) -> None:
    result = GitStatusCheckerService().inspect(tmp_path)

    assert result.is_git_repo is False
    assert result.blocked is True
    assert result.errors


def test_git_status_checker_detects_dirty_tree_outside_task_scope(tmp_path: Path) -> None:
    _init_git_repo(tmp_path)
    tracked_file = tmp_path / "tracked.txt"
    tracked_file.write_text("base\n", encoding="utf-8")
    _run_git(tmp_path, "add", "tracked.txt")
    _run_git(tmp_path, "commit", "-m", "init")
    tracked_file.write_text("base\nchanged\n", encoding="utf-8")

    result = GitStatusCheckerService().inspect(
        tmp_path,
        allowed_changed_files=["allowed.txt"],
    )

    assert result.is_git_repo is True
    assert result.blocked is True
    assert result.dirty_out_of_scope_files == ["tracked.txt"]
