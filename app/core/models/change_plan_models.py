"""Models for protected patch planning and execution."""

from pydantic import BaseModel, Field


class ChangeTarget(BaseModel):
    """A single file target allowed to be modified by a protected patch."""

    path: str
    reason: str
    allowed_operations: list[str] = Field(default_factory=list)
    target_symbols: list[str] = Field(default_factory=list)
    risk_level: str = "medium"
    test_suggestions: list[str] = Field(default_factory=list)


class ChangePlan(BaseModel):
    """A bounded change plan required before any protected patch execution."""

    task_id: str
    task_description: str
    repo_path: str
    summary: str
    allowed_files: list[str] = Field(default_factory=list)
    protected_files: list[str] = Field(default_factory=list)
    targets: list[ChangeTarget] = Field(default_factory=list)
    max_changed_files: int = 3
    max_diff_lines: int = 120
    requires_tests: bool = True
    test_commands: list[str] = Field(default_factory=list)
    rollback_required: bool = True
    warnings: list[str] = Field(default_factory=list)
    risks: list[str] = Field(default_factory=list)
    blocked: bool = False


class PatchExecutionRequest(BaseModel):
    """Input request for the protected patch executor."""

    repo_path: str
    change_plan: ChangePlan | None = None
    patch_content: str | None = None
    dry_run: bool = True
    apply: bool = False
    yes: bool = False
    auto_rollback_on_fail: bool = False


class FileBackup(BaseModel):
    """Backup metadata for a file touched by protected patch execution."""

    path: str
    backup_path: str
    created_at: str
    created_new_file: bool = False


class PatchExecutionResult(BaseModel):
    """Output of protected patch execution."""

    status: str
    dry_run: bool = True
    applied: bool = False
    changed_files: list[str] = Field(default_factory=list)
    blocked_files: list[str] = Field(default_factory=list)
    backups: list[FileBackup] = Field(default_factory=list)
    diff_summary: str = ""
    diff_lines: int = 0
    validation_warnings: list[str] = Field(default_factory=list)
    validation_errors: list[str] = Field(default_factory=list)
    rollback_performed: bool = False
    rollback_errors: list[str] = Field(default_factory=list)
    report_path: str | None = None
    json_path: str | None = None
