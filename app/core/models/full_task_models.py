"""Models for full task orchestration pipeline."""

from pydantic import BaseModel, Field


class FullTaskStageStatus(BaseModel):
    """Execution state for one full-pipeline stage."""

    stage: str
    status: str = "pending"
    started_at: str | None = None
    finished_at: str | None = None
    report_path: str | None = None
    json_path: str | None = None
    warnings: list[str] = Field(default_factory=list)
    errors: list[str] = Field(default_factory=list)


class FullTaskResult(BaseModel):
    """Aggregated output of the full task execution pipeline."""

    task_id: str
    repo_path: str
    task_description: str
    overall_status: str = "pending"
    analysis_status: FullTaskStageStatus
    change_plan_status: FullTaskStageStatus
    patch_status: FullTaskStageStatus
    test_status: FullTaskStageStatus
    repair_status: FullTaskStageStatus
    git_status: FullTaskStageStatus
    final_report_status: FullTaskStageStatus
    archive_status: FullTaskStageStatus = Field(
        default_factory=lambda: FullTaskStageStatus(stage="archive")
    )
    final_report_path: str | None = None
    final_json_path: str | None = None
    archive_report_path: str | None = None
    archive_json_path: str | None = None
    generated_reports: list[str] = Field(default_factory=list)
    generated_json_files: list[str] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)
    errors: list[str] = Field(default_factory=list)
