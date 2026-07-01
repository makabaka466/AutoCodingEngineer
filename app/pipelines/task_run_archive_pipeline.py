"""Task-run archive pipeline."""

from __future__ import annotations

from pathlib import Path

from app.core.models.full_task_models import FullTaskResult
from app.core.models.task_run_models import TaskArtifact, TaskRunArchiveResult
from app.modules.artifact_index_builder.service import ArtifactIndexBuilderService
from app.modules.execution_audit_builder.service import ExecutionAuditBuilderService
from app.modules.task_archive_report_builder.service import TaskArchiveReportBuilderService
from app.modules.task_run_recorder.service import TaskRunRecorderService
from app.tools.full_task_result_loader import load_full_task_result_bundle


class TaskRunArchivePipeline:
    """Build a structured archive from a completed full-task result."""

    def __init__(self) -> None:
        self.task_run_recorder = TaskRunRecorderService()
        self.artifact_index_builder = ArtifactIndexBuilderService()
        self.execution_audit_builder = ExecutionAuditBuilderService()
        self.report_builder = TaskArchiveReportBuilderService()

    def run(
        self,
        full_result: FullTaskResult | None = None,
        full_result_json: Path | None = None,
        full_result_payload: dict[str, object] | None = None,
        include_missing_artifacts: bool = True,
    ) -> TaskRunArchiveResult:
        result, payload = self._resolve_inputs(
            full_result=full_result,
            full_result_json=full_result_json,
            full_result_payload=full_result_payload,
        )
        task_run = self.task_run_recorder.record(result, payload)
        artifact_index = self.artifact_index_builder.build(
            result=result,
            full_result_payload=payload,
            include_missing_artifacts=include_missing_artifacts,
        )
        task_run.artifacts = artifact_index.artifacts
        task_run = self.execution_audit_builder.build(
            task_run=task_run,
            result=result,
            full_result_payload=payload,
        )
        archive_result = self.report_builder.build(
            task_run=task_run,
            artifact_index_path=artifact_index.json_path,
        )
        archive_artifacts = [
            TaskArtifact(
                artifact_id=f"artifact-{len(task_run.artifacts) + 1:03d}",
                kind="archive_report",
                path=archive_result.report_path or "",
                related_stage="archive",
                format="md",
                exists=bool(
                    archive_result.report_path and Path(archive_result.report_path).exists()
                ),
                size_bytes=(
                    Path(archive_result.report_path).stat().st_size
                    if archive_result.report_path and Path(archive_result.report_path).exists()
                    else None
                ),
                summary="Task-run archive Markdown report.",
            ),
            TaskArtifact(
                artifact_id=f"artifact-{len(task_run.artifacts) + 2:03d}",
                kind="archive_json",
                path=archive_result.json_path or "",
                related_stage="archive",
                format="json",
                exists=bool(
                    archive_result.json_path and Path(archive_result.json_path).exists()
                ),
                size_bytes=(
                    Path(archive_result.json_path).stat().st_size
                    if archive_result.json_path and Path(archive_result.json_path).exists()
                    else None
                ),
                summary="Task-run archive JSON report.",
            ),
        ]
        task_run.artifacts.extend(archive_artifacts)
        archive_result.task_run = task_run
        archive_result.warnings = artifact_index.warnings + task_run.warnings
        return archive_result

    def _resolve_inputs(
        self,
        full_result: FullTaskResult | None,
        full_result_json: Path | None,
        full_result_payload: dict[str, object] | None,
    ) -> tuple[FullTaskResult, dict[str, object]]:
        if full_result is not None:
            if full_result_payload is not None:
                return full_result, full_result_payload
            if full_result_json is not None and full_result_json.exists():
                _, payload = load_full_task_result_bundle(full_result_json)
                return full_result, payload
            return full_result, {}
        if full_result_json is None:
            raise ValueError("archive mode requires full_result or full_result_json.")
        return load_full_task_result_bundle(full_result_json)
