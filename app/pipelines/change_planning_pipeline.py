"""Standardized change plan pipeline."""

from __future__ import annotations

from pathlib import Path

from app.core.models.change_plan_models import ChangePlanReport
from app.modules.change_plan_builder.service import ChangePlanBuilderService
from app.modules.change_plan_enricher.service import ChangePlanEnricherService
from app.modules.change_plan_report_builder.service import ChangePlanReportBuilderService
from app.modules.change_plan_validator.service import ChangePlanValidatorService
from app.pipelines.analysis_pipeline import AnalysisPipeline
from app.tools.analysis_result_loader import load_analysis_pipeline_result


class ChangePlanningPipeline:
    """Build, enrich, validate, and report a standardized change plan."""

    def __init__(self) -> None:
        self.analysis_pipeline = AnalysisPipeline()
        self.change_plan_builder = ChangePlanBuilderService()
        self.change_plan_enricher = ChangePlanEnricherService()
        self.change_plan_validator = ChangePlanValidatorService()
        self.report_builder = ChangePlanReportBuilderService()

    def run(
        self,
        project_path: Path,
        task_description: str | None = None,
        analysis_result: object | None = None,
        analysis_json: Path | None = None,
        change_plan_max_files: int = 3,
        change_plan_max_diff_lines: int = 120,
        change_plan_allowed_files: list[str] | None = None,
        change_plan_protected_files: list[str] | None = None,
        change_plan_test_commands: list[str] | None = None,
        change_plan_manual_review: bool = False,
        change_plan_risk_level: str | None = None,
        llm_enabled: bool = False,
    ) -> ChangePlanReport:
        pipeline_result = self._resolve_analysis_result(
            project_path=project_path,
            task_description=task_description,
            analysis_result=analysis_result,
            analysis_json=analysis_json,
            llm_enabled=llm_enabled,
        )
        plan = self.change_plan_builder.build(
            pipeline_result,
            extra_allowed_files=change_plan_allowed_files,
            extra_protected_files=change_plan_protected_files,
            max_changed_files=change_plan_max_files,
            max_diff_lines=change_plan_max_diff_lines,
        )
        plan = self.change_plan_enricher.enrich(
            plan,
            pipeline_result.analysis,
            pipeline_result.scope_control,
        )
        if change_plan_test_commands:
            plan.test_commands = self._dedupe(change_plan_test_commands)
        if change_plan_risk_level:
            plan.global_risk_level = change_plan_risk_level
        if change_plan_manual_review:
            plan.manual_review_required = True
            plan.manual_review_reasons = self._dedupe(
                plan.manual_review_reasons
                + ["Manual review was explicitly required by pipeline options."]
            )

        validation = self.change_plan_validator.validate(plan)
        plan.allowed_files = validation.normalized_allowed_files
        plan.protected_files = validation.normalized_protected_files
        plan.targets = validation.effective_targets
        plan.manual_review_required = validation.manual_review_required
        plan.manual_review_reasons = validation.manual_review_reasons
        plan.blocked = validation.blocked
        if validation.errors:
            plan.blocked_reasons = self._dedupe(plan.blocked_reasons + validation.errors)
        return self.report_builder.build(plan=plan, validation=validation)

    def _resolve_analysis_result(
        self,
        project_path: Path,
        task_description: str | None,
        analysis_result: object | None,
        analysis_json: Path | None,
        llm_enabled: bool,
    ):
        if analysis_result is not None:
            return analysis_result
        if analysis_json is not None:
            return load_analysis_pipeline_result(analysis_json)
        if not task_description:
            raise ValueError("change-plan mode requires task_description or analysis_json.")
        return self.analysis_pipeline.run(
            description=task_description,
            project_path=project_path,
            llm_enabled=llm_enabled,
        )

    def _dedupe(self, items: list[str]) -> list[str]:
        deduped: list[str] = []
        seen: set[str] = set()
        for item in items:
            normalized = item.strip()
            if normalized and normalized not in seen:
                deduped.append(normalized)
                seen.add(normalized)
        return deduped
