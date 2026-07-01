"""Protected patch planning and execution pipeline."""

from __future__ import annotations

import json
from pathlib import Path

from app.core.models.change_plan_models import (
    ChangePlan,
    PatchExecutionRequest,
    PatchExecutionResult,
)
from app.modules.change_plan_builder.service import ChangePlanBuilderService
from app.modules.change_plan_enricher.service import ChangePlanEnricherService
from app.modules.change_plan_validator.service import ChangePlanValidatorService
from app.modules.patch_execution_report_builder.service import PatchExecutionReportBuilderService
from app.modules.protected_patch_executor.service import ProtectedPatchExecutorService
from app.pipelines.analysis_pipeline import AnalysisPipeline


class ProtectedPatchPipelineResult(PatchExecutionResult):
    """Extended protected patch pipeline output."""

    change_plan: ChangePlan | None = None
    change_plan_path: str | None = None


class ProtectedPatchPipeline:
    """Build a change plan and execute a protected patch within that boundary."""

    def __init__(self) -> None:
        self.analysis_pipeline = AnalysisPipeline()
        self.change_plan_builder = ChangePlanBuilderService()
        self.change_plan_enricher = ChangePlanEnricherService()
        self.change_plan_validator = ChangePlanValidatorService()
        self.executor = ProtectedPatchExecutorService()
        self.report_builder = PatchExecutionReportBuilderService()

    def run(
        self,
        project_path: Path,
        task_description: str | None = None,
        patch_content: str | None = None,
        change_plan: ChangePlan | None = None,
        change_plan_file: Path | None = None,
        patch_dry_run: bool = True,
        patch_apply: bool = False,
        patch_yes: bool = False,
        patch_auto_rollback: bool = False,
        patch_max_diff_lines: int | None = None,
        patch_max_changed_files: int | None = None,
        patch_allowed_files: list[str] | None = None,
        patch_protected_files: list[str] | None = None,
        llm_enabled: bool = False,
    ) -> ProtectedPatchPipelineResult:
        effective_plan = change_plan or self._load_change_plan(change_plan_file)
        if effective_plan is None:
            if not task_description:
                result = PatchExecutionResult(
                    status="blocked",
                    dry_run=True,
                    validation_errors=["Task description or change plan file is required."],
                )
                report_paths = self.report_builder.build(change_plan=None, result=result)
                return ProtectedPatchPipelineResult(
                    **result.model_dump(),
                    change_plan=None,
                    change_plan_path=None,
                    report_path=str(report_paths.markdown_path),
                    json_path=str(report_paths.json_path),
                )
            analysis_result = self.analysis_pipeline.run(
                description=task_description,
                project_path=project_path,
                llm_enabled=llm_enabled,
            )
            # If the caller does not provide a plan,
            # derive one from analysis instead of writing unbounded patches.
            effective_plan = self.change_plan_builder.build(
                analysis_result,
                extra_allowed_files=patch_allowed_files,
                extra_protected_files=patch_protected_files,
                max_changed_files=patch_max_changed_files or 3,
                max_diff_lines=patch_max_diff_lines or 120,
            )
            effective_plan = self.change_plan_enricher.enrich(
                effective_plan,
                analysis_result.analysis,
                analysis_result.scope_control,
            )

        if patch_max_diff_lines is not None:
            effective_plan.max_diff_lines = patch_max_diff_lines
        if patch_max_changed_files is not None:
            effective_plan.max_changed_files = patch_max_changed_files
        if patch_allowed_files:
            for item in patch_allowed_files:
                normalized = item.replace("\\", "/")
                if normalized not in effective_plan.allowed_files:
                    effective_plan.allowed_files.append(normalized)
        if patch_protected_files:
            for item in patch_protected_files:
                normalized = item.replace("\\", "/")
                if normalized not in effective_plan.protected_files:
                    effective_plan.protected_files.append(normalized)

        validation = self.change_plan_validator.validate(effective_plan)
        effective_plan.allowed_files = validation.normalized_allowed_files
        effective_plan.protected_files = validation.normalized_protected_files
        effective_plan.targets = validation.effective_targets
        effective_plan.manual_review_required = validation.manual_review_required
        effective_plan.manual_review_reasons = validation.manual_review_reasons
        effective_plan.blocked = validation.blocked
        if validation.errors:
            effective_plan.blocked_reasons = list(
                dict.fromkeys(effective_plan.blocked_reasons + validation.errors)
            )

        request = PatchExecutionRequest(
            repo_path=str(project_path),
            change_plan=effective_plan,
            patch_content=patch_content,
            dry_run=patch_dry_run or not (patch_apply and patch_yes),
            apply=patch_apply,
            yes=patch_yes,
            auto_rollback_on_fail=patch_auto_rollback,
        )
        # Keep execution behind a single request object so
        # CLI and full-pipeline callers share the same guardrails.
        execution_result = self.executor.execute(request)
        report_paths = self.report_builder.build(
            change_plan=effective_plan,
            result=execution_result,
        )
        change_plan_path = self._write_change_plan(project_path, effective_plan)
        execution_payload = execution_result.model_dump()
        execution_payload["report_path"] = str(report_paths.markdown_path)
        execution_payload["json_path"] = str(report_paths.json_path)
        return ProtectedPatchPipelineResult(
            **execution_payload,
            change_plan=effective_plan,
            change_plan_path=str(change_plan_path),
        )

    def _load_change_plan(self, change_plan_file: Path | None) -> ChangePlan | None:
        if change_plan_file is None or not change_plan_file.exists():
            return None
        payload = json.loads(change_plan_file.read_text(encoding="utf-8"))
        if "plan" in payload:
            payload = payload["plan"]
        if "change_plan" in payload:
            payload = payload["change_plan"]
        return ChangePlan.model_validate(payload)

    def _write_change_plan(self, project_path: Path, change_plan: ChangePlan) -> Path:
        # Persist the effective plan used for execution so
        # later reports and audits can point to the exact boundary.
        output_dir = project_path / "outputs" / "json"
        output_dir.mkdir(parents=True, exist_ok=True)
        path = output_dir / f"{change_plan.task_id}.json"
        path.write_text(
            json.dumps(change_plan.model_dump(mode="json"), ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        return path
