"""Models for controlled code change workflow."""

from pydantic import BaseModel, Field


class CandidateChangeFile(BaseModel):
    """A file considered for controlled modification."""

    path: str
    reason: str
    score: float
    can_modify: bool
    block_reasons: list[str] = Field(default_factory=list)
    related_evidence: list[str] = Field(default_factory=list)
    protected_level: str = "normal"


class ChangePlan(BaseModel):
    """A bounded plan describing what may be changed."""

    task_summary: str
    change_goal: str
    candidate_files: list[CandidateChangeFile] = Field(default_factory=list)
    allowed_changes: list[str] = Field(default_factory=list)
    forbidden_changes: list[str] = Field(default_factory=list)
    protected_logic: list[str] = Field(default_factory=list)
    risk_level: str
    risk_reasons: list[str] = Field(default_factory=list)
    require_human_confirmation: bool = True
    uncertainties: list[str] = Field(default_factory=list)


class PatchOperation(BaseModel):
    """A single file mutation operation."""

    file_path: str
    operation_type: str
    target_hint: str
    old_text: str | None = None
    new_text: str
    reason: str


class PatchValidationResult(BaseModel):
    """Validation result for a patch operation."""

    passed: bool
    warnings: list[str] = Field(default_factory=list)
    errors: list[str] = Field(default_factory=list)


class PatchPlan(BaseModel):
    """A bounded set of patch operations."""

    change_plan: ChangePlan | None
    operations: list[PatchOperation] = Field(default_factory=list)
    dry_run: bool = True
    warnings: list[str] = Field(default_factory=list)
    blocked: bool = False
    blocked_reasons: list[str] = Field(default_factory=list)
    requires_confirmation: bool = True
    protected_level: str = "normal"


class DiffGuardResult(BaseModel):
    """Result of post-patch guard verification."""

    passed: bool
    changed_files: list[str] = Field(default_factory=list)
    out_of_scope_files: list[str] = Field(default_factory=list)
    protected_files_changed: list[str] = Field(default_factory=list)
    forbidden_change_hits: list[str] = Field(default_factory=list)
    diff_line_count: int = 0
    warnings: list[str] = Field(default_factory=list)
    errors: list[str] = Field(default_factory=list)


class PatchApplyResult(BaseModel):
    """Outcome of applying a patch plan."""

    applied: bool
    changed_files: list[str] = Field(default_factory=list)
    skipped_files: list[str] = Field(default_factory=list)
    failed_operations: list[str] = Field(default_factory=list)
    diff_summary: str = ""
    guard_result: DiffGuardResult | None = None
    backup_id: str | None = None
