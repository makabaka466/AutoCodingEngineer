"""Models for task-run archive and execution audit."""

from __future__ import annotations

from pydantic import BaseModel, Field


class TaskRunStage(BaseModel):
    """Timeline and outcome details for one archive stage."""

    name: str
    status: str
    started_at: str | None = None
    finished_at: str | None = None
    duration_ms: int | None = None
    report_path: str | None = None
    json_path: str | None = None
    summary: str = ""
    skipped_reason: str | None = None
    blocked_reason: str | None = None
    warnings: list[str] = Field(default_factory=list)
    errors: list[str] = Field(default_factory=list)


class TaskArtifact(BaseModel):
    """Indexed artifact emitted by a task run."""

    artifact_id: str
    kind: str
    path: str
    related_stage: str
    format: str
    exists: bool
    size_bytes: int | None = None
    summary: str | None = None


class DecisionRecord(BaseModel):
    """A notable execution decision derived from pipeline outcomes."""

    decision_id: str
    stage: str
    decision: str
    reason: str
    inputs: list[str] = Field(default_factory=list)
    outcome: str
    created_at: str


class RiskAuditRecord(BaseModel):
    """Structured risk entry for one stage."""

    stage: str
    risk_level: str
    risk_reason: str
    affected_files: list[str] = Field(default_factory=list)
    mitigation: str | None = None


class ConfirmationRecord(BaseModel):
    """Captured confirmation requirement for a risky action."""

    action: str
    required: bool
    provided: bool
    flag_name: str | None = None
    outcome: str
    stage: str


class ManualReviewItem(BaseModel):
    """A human review checkpoint derived from execution results."""

    stage: str
    reason: str
    related_files: list[str] = Field(default_factory=list)
    required_before: str
    severity: str


class TaskRun(BaseModel):
    """Unified archive object for one full task execution."""

    run_id: str
    task_id: str
    task_description: str
    repo_path: str
    branch_name: str | None = None
    base_branch: str | None = None
    commit_hash_before: str | None = None
    commit_hash_after: str | None = None
    started_at: str
    finished_at: str | None = None
    overall_status: str
    stages: list[TaskRunStage] = Field(default_factory=list)
    artifacts: list[TaskArtifact] = Field(default_factory=list)
    decisions: list[DecisionRecord] = Field(default_factory=list)
    risk_audits: list[RiskAuditRecord] = Field(default_factory=list)
    confirmations: list[ConfirmationRecord] = Field(default_factory=list)
    manual_review_items: list[ManualReviewItem] = Field(default_factory=list)
    next_actions: list[str] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)
    errors: list[str] = Field(default_factory=list)


class ArtifactIndexResult(BaseModel):
    """Artifact index output and sidecar file path."""

    artifacts: list[TaskArtifact] = Field(default_factory=list)
    json_path: str | None = None
    warnings: list[str] = Field(default_factory=list)


class TaskRunArchiveResult(BaseModel):
    """Top-level result of task-run archive generation."""

    task_run: TaskRun
    artifact_index_path: str | None = None
    report_path: str | None = None
    json_path: str | None = None
    warnings: list[str] = Field(default_factory=list)
    errors: list[str] = Field(default_factory=list)
