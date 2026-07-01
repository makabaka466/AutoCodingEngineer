from __future__ import annotations

import subprocess
from pathlib import Path

import pytest

from app.pipelines.git_workflow_pipeline import GitWorkflowPipeline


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


def test_git_workflow_pipeline_dry_run_generates_plans_and_reports(tmp_path: Path) -> None:
    _init_git_repo(tmp_path)
    tracked_file = tmp_path / "tracked.txt"
    tracked_file.write_text("base\n", encoding="utf-8")
    _run_git(tmp_path, "add", "tracked.txt")
    _run_git(tmp_path, "commit", "-m", "init")
    tracked_file.write_text("base\nchanged\n", encoding="utf-8")

    result = GitWorkflowPipeline().run(
        project_path=tmp_path,
        task_description="Fix tracked file regression",
        allowed_changed_files=["tracked.txt"],
    )

    assert result.status_check.blocked is False
    assert result.branch_plan.branch_name.startswith("fix/")
    assert result.workflow_report_paths.markdown_path.exists()
    assert result.pr_description_paths.json_path.exists()
    assert result.execution_summary.commit_created is False


def test_git_workflow_pipeline_blocks_commit_without_git_yes(tmp_path: Path) -> None:
    _init_git_repo(tmp_path)
    tracked_file = tmp_path / "tracked.txt"
    tracked_file.write_text("base\n", encoding="utf-8")
    _run_git(tmp_path, "add", "tracked.txt")
    _run_git(tmp_path, "commit", "-m", "init")
    tracked_file.write_text("base\nchanged\n", encoding="utf-8")

    with pytest.raises(ValueError, match="requires --git-yes"):
        GitWorkflowPipeline().run(
            project_path=tmp_path,
            task_description="Fix tracked file regression",
            create_commit=True,
        )
