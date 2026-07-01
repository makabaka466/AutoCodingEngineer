"""Build TaskRun archive objects from full pipeline results."""

from __future__ import annotations

from datetime import datetime
from uuid import uuid4

from app.core.models.full_task_models import FullTaskResult, FullTaskStageStatus
from app.core.models.task_run_models import ManualReviewItem, TaskRun, TaskRunStage
from app.tools.git_tool import GitTool


class TaskRunRecorderService:
    """Convert orchestration results into a uniform TaskRun skeleton."""

    STAGE_NAMES = [
        "analysis",
        "change-plan",
        "patch",
        "test",
        "repair-loop",
        "git-workflow",
        "final-report",
        "archive",
    ]

    def __init__(self, git_tool: GitTool | None = None) -> None:
        self.git_tool = git_tool or GitTool()

    def record(
        self,
        result: FullTaskResult,
        full_result_payload: dict[str, object] | None = None,
    ) -> TaskRun:
        payload = full_result_payload or {}
        branch_name = self.git_tool.get_current_branch(self._project_path(result))
        commit_hash_after = (
            self.git_tool.get_head_sha(self._project_path(result))
            if self.git_tool.is_git_repo(self._project_path(result))
            else None
        )
        warnings = list(result.warnings)
        if "change_plan_summary" not in payload:
            warnings.append("Archive recorder did not receive change_plan_summary payload.")
        task_run = TaskRun(
            run_id=f"task-run-{uuid4().hex[:8]}",
            task_id=result.task_id,
            task_description=result.task_description,
            repo_path=result.repo_path,
            branch_name=branch_name,
            base_branch=None,
            commit_hash_before=None,
            commit_hash_after=commit_hash_after,
            started_at=self._first_started_at(result) or datetime.now().isoformat(),
            finished_at=self._last_finished_at(result),
            overall_status=result.overall_status,
            stages=self._build_stages(result),
            warnings=warnings,
            errors=list(result.errors),
            manual_review_items=self._build_manual_review_items(payload),
        )
        return task_run

    def _project_path(self, result: FullTaskResult):
        from pathlib import Path

        return Path(result.repo_path)

    def _build_stages(self, result: FullTaskResult) -> list[TaskRunStage]:
        stages: list[TaskRunStage] = []
        for stage_status in self._iter_stage_statuses(result):
            stages.append(
                TaskRunStage(
                    name=stage_status.stage,
                    status=stage_status.status,
                    started_at=stage_status.started_at,
                    finished_at=stage_status.finished_at,
                    duration_ms=self._duration_ms(stage_status),
                    report_path=stage_status.report_path,
                    json_path=stage_status.json_path,
                    summary=self._build_stage_summary(stage_status),
                    skipped_reason=(
                        stage_status.warnings[0]
                        if stage_status.status == "skipped" and stage_status.warnings
                        else None
                    ),
                    blocked_reason=(
                        stage_status.errors[0]
                        if stage_status.status == "blocked" and stage_status.errors
                        else None
                    ),
                    warnings=list(stage_status.warnings),
                    errors=list(stage_status.errors),
                )
            )
        return stages

    def _iter_stage_statuses(self, result: FullTaskResult) -> list[FullTaskStageStatus]:
        return [
            result.analysis_status,
            result.change_plan_status,
            result.patch_status,
            result.test_status,
            result.repair_status,
            result.git_status,
            result.final_report_status,
            result.archive_status,
        ]

    def _duration_ms(self, stage_status: FullTaskStageStatus) -> int | None:
        if not stage_status.started_at or not stage_status.finished_at:
            return None
        start = datetime.fromisoformat(stage_status.started_at)
        end = datetime.fromisoformat(stage_status.finished_at)
        return max(int((end - start).total_seconds() * 1000), 0)

    def _build_stage_summary(self, stage_status: FullTaskStageStatus) -> str:
        if stage_status.status == "success":
            return f"{stage_status.stage} completed successfully."
        if stage_status.status == "failed":
            return (
                f"{stage_status.stage} failed: {stage_status.errors[0]}"
                if stage_status.errors
                else f"{stage_status.stage} failed."
            )
        if stage_status.status == "blocked":
            return (
                f"{stage_status.stage} was blocked: {stage_status.errors[0]}"
                if stage_status.errors
                else f"{stage_status.stage} was blocked."
            )
        if stage_status.status == "skipped":
            return (
                f"{stage_status.stage} was skipped: {stage_status.warnings[0]}"
                if stage_status.warnings
                else f"{stage_status.stage} was skipped."
            )
        return f"{stage_status.stage} status: {stage_status.status}"

    def _first_started_at(self, result: FullTaskResult) -> str | None:
        values = [
            stage.started_at
            for stage in self._iter_stage_statuses(result)
            if stage.started_at is not None
        ]
        return min(values) if values else None

    def _last_finished_at(self, result: FullTaskResult) -> str | None:
        values = [
            stage.finished_at
            for stage in self._iter_stage_statuses(result)
            if stage.finished_at is not None
        ]
        return max(values) if values else None

    def _build_manual_review_items(
        self,
        payload: dict[str, object],
    ) -> list[ManualReviewItem]:
        summary = payload.get("change_plan_summary", {})
        if not isinstance(summary, dict) or not summary.get("manual_review_required"):
            return []
        related_files = [
            *summary.get("allowed_files", []),
            *summary.get("protected_files", []),
        ]
        return [
            ManualReviewItem(
                stage="change-plan",
                reason=reason,
                related_files=related_files,
                required_before="patch apply",
                severity="high" if summary.get("global_risk_level") == "high" else "medium",
            )
            for reason in summary.get("manual_review_reasons", []) or ["Manual review required."]
        ]
