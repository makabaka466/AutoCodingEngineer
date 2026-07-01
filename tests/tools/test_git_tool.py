from __future__ import annotations

import subprocess
from pathlib import Path

from app.tools.git_tool import GitTool


def _run_git(repo_path: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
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


def test_git_tool_detects_non_repo(tmp_path: Path) -> None:
    tool = GitTool()
    status = tool.get_status(tmp_path)

    assert status.is_git_repo is False
    assert status.repo_root is None
    assert status.branch_name is None
    assert status.clean is True
    assert status.changed_files == []


def test_git_tool_reads_branch_and_repo_root(tmp_path: Path) -> None:
    _init_git_repo(tmp_path)
    tracked_file = tmp_path / "README.md"
    tracked_file.write_text("# demo\n", encoding="utf-8")
    _run_git(tmp_path, "add", "README.md")
    _run_git(tmp_path, "commit", "-m", "init")

    tool = GitTool()
    status = tool.get_status(tmp_path)

    assert status.is_git_repo is True
    assert Path(status.repo_root).resolve() == tmp_path.resolve()
    assert status.branch_name
    assert status.clean is True
    assert tool.get_head_sha(tmp_path)


def test_git_tool_parses_porcelain_status(tmp_path: Path) -> None:
    _init_git_repo(tmp_path)
    tracked_file = tmp_path / "tracked.txt"
    tracked_file.write_text("line-1\n", encoding="utf-8")
    _run_git(tmp_path, "add", "tracked.txt")
    _run_git(tmp_path, "commit", "-m", "init")

    tracked_file.write_text("line-1\nline-2\n", encoding="utf-8")
    staged_file = tmp_path / "staged.txt"
    staged_file.write_text("staged\n", encoding="utf-8")
    _run_git(tmp_path, "add", "staged.txt")
    untracked_file = tmp_path / "new.txt"
    untracked_file.write_text("new\n", encoding="utf-8")

    tool = GitTool()
    status = tool.get_status(tmp_path)

    assert status.is_git_repo is True
    assert sorted(status.staged_files) == ["staged.txt"]
    assert sorted(status.unstaged_files) == ["tracked.txt"]
    assert sorted(status.untracked_files) == ["new.txt"]
    assert sorted(status.changed_files) == ["new.txt", "staged.txt", "tracked.txt"]
    assert status.clean is False


def test_git_tool_collects_diff_summaries(tmp_path: Path) -> None:
    _init_git_repo(tmp_path)
    tracked_file = tmp_path / "tracked.txt"
    tracked_file.write_text("line-1\n", encoding="utf-8")
    _run_git(tmp_path, "add", "tracked.txt")
    _run_git(tmp_path, "commit", "-m", "init")

    tracked_file.write_text("line-1\nline-2\n", encoding="utf-8")

    tool = GitTool()
    diff_summary = tool.get_diff_summary(tmp_path)
    diff_names = tool.get_diff_names(tmp_path)

    assert "tracked.txt" in diff_summary.raw_stat
    assert diff_summary.file_paths == ["tracked.txt"]
    assert diff_names == ["tracked.txt"]


def test_git_tool_can_create_branch_stage_and_commit(tmp_path: Path) -> None:
    _init_git_repo(tmp_path)
    tracked_file = tmp_path / "tracked.txt"
    tracked_file.write_text("line-1\n", encoding="utf-8")
    _run_git(tmp_path, "add", "tracked.txt")
    _run_git(tmp_path, "commit", "-m", "init")

    tool = GitTool()
    branch_name = tool.create_branch(tmp_path, "feature/demo")
    tracked_file.write_text("line-1\nline-2\n", encoding="utf-8")
    staged_paths = tool.stage_files(tmp_path, ["tracked.txt"])
    commit_sha = tool.commit(tmp_path, "feat: update tracked file")

    assert branch_name == "feature/demo"
    assert staged_paths == ["tracked.txt"]
    assert len(commit_sha) >= 7
    assert tool.get_current_branch(tmp_path) == "feature/demo"
