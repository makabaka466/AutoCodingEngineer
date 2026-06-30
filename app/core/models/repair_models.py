"""Models for failure analysis and repair loops."""

from pydantic import BaseModel, Field


class FailureContext(BaseModel):
    """Captured context from a failed verification run."""

    task_description: str | None = None
    project_path: str
    analysis_report_path: str | None = None
    change_report_path: str | None = None
    test_report_path: str | None = None
    log_index_path: str | None = None
    failed_commands: list[str] = Field(default_factory=list)
    failure_categories: list[str] = Field(default_factory=list)
    stdout_preview: str | None = None
    stderr_preview: str | None = None
    changed_files: list[str] = Field(default_factory=list)
    diff_summary: str | None = None
    uncertainties: list[str] = Field(default_factory=list)


class FailureAnalysis(BaseModel):
    """Structured explanation of a failed verification run."""

    summary: str
    failure_categories: list[str]
    likely_causes: list[str] = Field(default_factory=list)
    related_files: list[str] = Field(default_factory=list)
    is_related_to_current_change: bool | None = None
    confidence: float = 0.0
    can_auto_repair: bool = False
    auto_repair_block_reasons: list[str] = Field(default_factory=list)
    suggested_actions: list[str] = Field(default_factory=list)
    need_human_confirmation: bool = True
    llm_used: bool = False
    llm_error_message: str | None = None
    uncertainties: list[str] = Field(default_factory=list)


class RepairAction(BaseModel):
    """A single action within a repair round."""

    action_type: str
    target_file: str | None = None
    reason: str
    risk_level: str = "medium"
    requires_human_confirmation: bool = True


class RepairPlan(BaseModel):
    """Planned actions for one repair round."""

    round_no: int
    goal: str
    failure_analysis: FailureAnalysis
    actions: list[RepairAction]
    candidate_files: list[str] = Field(default_factory=list)
    blocked: bool = False
    blocked_reasons: list[str] = Field(default_factory=list)
    risk_level: str = "medium"
    should_apply_patch: bool = False
    should_run_tests_after_repair: bool = True
    patch_generation_allowed: bool = False
    patch_generation_block_reasons: list[str] = Field(default_factory=list)
    expected_changed_files: list[str] = Field(default_factory=list)
    expected_diff_line_limit: int = 80
    uncertainties: list[str] = Field(default_factory=list)


class RepairRoundResult(BaseModel):
    """Result of one repair round."""

    round_no: int
    failure_analysis: FailureAnalysis
    repair_plan: RepairPlan
    patch_plan_path: str | None = None
    patch_applied: bool = False
    patch_apply_result_path: str | None = None
    change_report_path: str | None = None
    diff_guard_passed: bool | None = None
    diff_guard_errors: list[str] = Field(default_factory=list)
    test_report_path: str | None = None
    tests_passed: bool | None = None
    stopped_reason: str | None = None
    warnings: list[str] = Field(default_factory=list)
    errors: list[str] = Field(default_factory=list)


class RepairLoopResult(BaseModel):
    """Overall result of a repair loop execution."""

    task_description: str | None = None
    project_path: str
    max_rounds: int
    total_rounds: int
    final_status: str
    rounds: list[RepairRoundResult] = Field(default_factory=list)
    final_summary: str
    report_markdown_path: str = ""
    report_json_path: str = ""
    repair_applied: bool = False
    tests_finally_passed: bool | None = None


class RepairSafetyDecision(BaseModel):
    """Structured safety decision for a repair round."""

    allowed: bool
    level: str
    reasons: list[str] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)


class ReportLoaderResult(BaseModel):
    """Structured result for loading saved JSON reports."""

    success: bool
    payload: dict | None = None
    error_message: str | None = None
