"""Git workflow models."""

from pathlib import Path

from pydantic import BaseModel, Field

from app.core.models.report import ReportPaths


class GitChangedFile(BaseModel):
    """A single file entry parsed from git porcelain status."""

    path: str
    index_status: str
    worktree_status: str
    staged: bool
    modified: bool
    untracked: bool = False


class GitStatusSnapshot(BaseModel):
    """Structured working tree summary for downstream workflow modules."""

    is_git_repo: bool
    repo_root: str | None = None
    branch_name: str | None = None
    files: list[GitChangedFile] = Field(default_factory=list)
    porcelain_lines: list[str] = Field(default_factory=list)
    staged_files: list[str] = Field(default_factory=list)
    unstaged_files: list[str] = Field(default_factory=list)
    untracked_files: list[str] = Field(default_factory=list)
    changed_files: list[str] = Field(default_factory=list)
    clean: bool = True


class GitDiffSummary(BaseModel):
    """Human-readable diff summary data from `git diff --stat`."""

    raw_stat: str = ""
    file_paths: list[str] = Field(default_factory=list)


class GitStatusCheckResult(BaseModel):
    """Policy-oriented repository status assessment."""

    is_git_repo: bool
    branch_name: str | None = None
    repo_root: str | None = None
    clean: bool = True
    changed_files: list[str] = Field(default_factory=list)
    allowed_changed_files: list[str] = Field(default_factory=list)
    dirty_out_of_scope_files: list[str] = Field(default_factory=list)
    blocked: bool = False
    warnings: list[str] = Field(default_factory=list)
    errors: list[str] = Field(default_factory=list)


class BranchPlan(BaseModel):
    """Suggested or executed task branch."""

    branch_name: str
    source_branch: str | None = None
    prefix: str = "task"
    blocked: bool = False
    blocked_reasons: list[str] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)


class CommitPlan(BaseModel):
    """Suggested or executed commit metadata."""

    message: str
    commit_type: str
    subject: str
    body_lines: list[str] = Field(default_factory=list)
    tests_passed: bool | None = None
    blocked: bool = False
    blocked_reasons: list[str] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)


class GitWorkflowExecutionSummary(BaseModel):
    """Execution details for local git operations."""

    branch_created: bool = False
    branch_name: str | None = None
    commit_created: bool = False
    commit_sha: str | None = None
    staged_files: list[str] = Field(default_factory=list)
    git_yes: bool = False


class GitWorkflowPipelineResult(BaseModel):
    """Top-level output of the git workflow pipeline."""

    project_path: Path
    task_description: str
    status_check: GitStatusCheckResult
    branch_plan: BranchPlan
    commit_plan: CommitPlan
    pr_description_paths: ReportPaths
    workflow_report_paths: ReportPaths
    execution_summary: GitWorkflowExecutionSummary
