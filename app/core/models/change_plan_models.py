"""Models for protected patch planning and execution."""

from datetime import datetime

from pydantic import BaseModel, Field


class ChangeTarget(BaseModel):
    """A single file target allowed to be modified by a protected patch."""

    path: str
    reason: str
    edit_intent: str = "unknown"
    allowed_operations: list[str] = Field(default_factory=list)
    target_symbols: list[str] = Field(default_factory=list)
    risk_level: str = "medium"
    test_suggestions: list[str] = Field(default_factory=list)
    rollback_hint: str | None = None
    manual_review_required: bool = False
    manual_review_reasons: list[str] = Field(default_factory=list)
    confidence: float = 0.0
    evidence: list[str] = Field(default_factory=list)


class ChangePlan(BaseModel):
    """A bounded change plan required before any protected patch execution."""

    plan_id: str = ""
    task_id: str
    task_description: str
    repo_path: str
    summary: str
    task_type: str = "unknown"
    task_type_reason: str = ""
    allowed_files: list[str] = Field(default_factory=list)
    protected_files: list[str] = Field(default_factory=list)
    targets: list[ChangeTarget] = Field(default_factory=list)
    global_risk_level: str = "medium"
    manual_review_required: bool = False
    manual_review_reasons: list[str] = Field(default_factory=list)
    max_changed_files: int = 3
    max_diff_lines: int = 120
    requires_tests: bool = True
    test_commands: list[str] = Field(default_factory=list)
    rollback_strategy: str = "restore from backups before patch execution"
    rollback_required: bool = True
    warnings: list[str] = Field(default_factory=list)
    risks: list[str] = Field(default_factory=list)
    blocked: bool = False
    blocked_reasons: list[str] = Field(default_factory=list)
    created_at: str = Field(default_factory=lambda: datetime.now().isoformat())


class ChangePlanValidationResult(BaseModel):
    """Validation result for a standardized change plan."""

    valid: bool
    blocked: bool = False
    errors: list[str] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)
    normalized_allowed_files: list[str] = Field(default_factory=list)
    normalized_protected_files: list[str] = Field(default_factory=list)
    effective_targets: list[ChangeTarget] = Field(default_factory=list)
    manual_review_required: bool = False
    manual_review_reasons: list[str] = Field(default_factory=list)


class ChangePlanReport(BaseModel):
    """Combined change plan, validation result, and report outputs."""

    plan: ChangePlan
    validation: ChangePlanValidationResult
    report_path: str | None = None
    json_path: str | None = None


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
