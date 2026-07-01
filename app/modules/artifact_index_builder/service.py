"""Collect task-run artifacts into a searchable index."""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

from app.core.models.full_task_models import FullTaskResult
from app.core.models.task_run_models import ArtifactIndexResult, TaskArtifact


class ArtifactIndexBuilderService:
    """Index known report and JSON outputs without reading full logs."""

    def __init__(self, output_root: Path | None = None) -> None:
        self.output_root = output_root or Path("outputs")

    def build(
        self,
        result: FullTaskResult,
        full_result_payload: dict[str, object] | None = None,
        include_missing_artifacts: bool = True,
    ) -> ArtifactIndexResult:
        payload = full_result_payload or {}
        entries = self._collect_entries(result, payload)
        artifacts: list[TaskArtifact] = []
        warnings: list[str] = []
        for index, entry in enumerate(entries, start=1):
            path = entry["path"]
            if not path:
                continue
            artifact = self._build_artifact(index=index, **entry)
            if artifact.exists or include_missing_artifacts:
                artifacts.append(artifact)
            if not artifact.exists:
                warnings.append(f"Missing artifact: {artifact.kind} -> {artifact.path}")

        json_dir = self.output_root / "json"
        json_dir.mkdir(parents=True, exist_ok=True)
        stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        json_path = json_dir / f"artifact-index-{stamp}.json"
        json_path.write_text(
            json.dumps(
                {
                    "task_id": result.task_id,
                    "repo_path": result.repo_path,
                    "artifacts": [item.model_dump(mode="json") for item in artifacts],
                },
                ensure_ascii=False,
                indent=2,
            ),
            encoding="utf-8",
        )
        return ArtifactIndexResult(
            artifacts=artifacts,
            json_path=str(json_path),
            warnings=warnings,
        )

    def _collect_entries(
        self,
        result: FullTaskResult,
        payload: dict[str, object],
    ) -> list[dict[str, str]]:
        change_plan_summary = payload.get("change_plan_summary", {}) if payload else {}
        test_summary = payload.get("test_summary", {}) if payload else {}
        repair_summary = payload.get("repair_summary", {}) if payload else {}
        git_summary = payload.get("git_summary", {}) if payload else {}
        entries = [
            self._entry("analysis_report", "analysis", result.analysis_status.report_path, "md"),
            self._entry("analysis_json", "analysis", result.analysis_status.json_path, "json"),
            self._entry(
                "change_plan_report",
                "change-plan",
                change_plan_summary.get("report_path"),
                "md",
            ),
            self._entry(
                "change_plan_json",
                "change-plan",
                change_plan_summary.get("json_path"),
                "json",
            ),
            self._entry("patch_report", "patch", result.patch_status.report_path, "md"),
            self._entry("patch_json", "patch", result.patch_status.json_path, "json"),
            self._entry("test_report", "test", result.test_status.report_path, "md"),
            self._entry("test_json", "test", result.test_status.json_path, "json"),
            self._entry("test_log_index", "test", test_summary.get("log_index_path"), "json"),
            self._entry("repair_report", "repair-loop", repair_summary.get("report_path"), "md"),
            self._entry("repair_json", "repair-loop", repair_summary.get("json_path"), "json"),
            self._entry(
                "git_workflow_report",
                "git-workflow",
                git_summary.get("report_path"),
                "md",
            ),
            self._entry(
                "git_workflow_json",
                "git-workflow",
                git_summary.get("json_path"),
                "json",
            ),
            self._entry("pr_description", "git-workflow", git_summary.get("pr_draft_path"), "md"),
            self._entry(
                "pr_description_json",
                "git-workflow",
                git_summary.get("pr_draft_json_path"),
                "json",
            ),
            self._entry("final_report", "final-report", result.final_report_path, "md"),
            self._entry("final_json", "final-report", result.final_json_path, "json"),
            self._entry(
                "archive_report",
                "archive",
                result.archive_report_path,
                "md",
            ),
            self._entry(
                "archive_json",
                "archive",
                result.archive_json_path,
                "json",
            ),
        ]
        return entries

    def _entry(self, kind: str, stage: str, path: str | None, fmt: str) -> dict[str, str]:
        return {"kind": kind, "related_stage": stage, "path": path or "", "format": fmt}

    def _build_artifact(
        self,
        index: int,
        kind: str,
        related_stage: str,
        path: str,
        format: str,
    ) -> TaskArtifact:
        target = Path(path)
        exists = target.exists()
        size_bytes = target.stat().st_size if exists and target.is_file() else None
        summary = (
            f"{related_stage} artifact present."
            if exists
            else f"{related_stage} artifact path recorded but file missing."
        )
        return TaskArtifact(
            artifact_id=f"artifact-{index:03d}",
            kind=kind,
            path=path,
            related_stage=related_stage,
            format=format,
            exists=exists,
            size_bytes=size_bytes,
            summary=summary,
        )
