"""Controlled change pipeline."""

from pathlib import Path

from pydantic import BaseModel

from app.modules.change_planner.service import ChangePlannerService
from app.modules.change_report_builder.service import ChangeReportBuilderService
from app.modules.diff_guard.service import DiffGuardService
from app.modules.patch_applier.service import PatchApplierService
from app.modules.patch_generator.service import PatchGeneratorService
from app.pipelines.analysis_pipeline import AnalysisPipeline
from app.pipelines.repair_loop_pipeline import RepairLoopPipeline
from app.pipelines.test_pipeline import TestPipeline
from app.tools.analysis_result_loader import load_analysis_pipeline_result


class ChangePipelineResult(BaseModel):
    """Output of the controlled change pipeline."""

    analysis_result: object | None = None
    change_plan: object | None = None
    patch_plan: object | None = None
    patch_apply_result: object | None = None
    change_report_paths: object | None = None
    test_pipeline_result: object | None = None
    repair_loop_result: object | None = None


class ChangePipeline:
    """Build change plans from analysis output."""

    def __init__(self) -> None:
        self.analysis_pipeline = AnalysisPipeline()
        self.change_planner = ChangePlannerService()
        self.patch_generator = PatchGeneratorService()
        self.diff_guard = DiffGuardService()
        self.change_report_builder = ChangeReportBuilderService()
        self.test_pipeline = TestPipeline()
        self.repair_loop_pipeline = RepairLoopPipeline()

    def run(
        self,
        project_path: Path,
        task_description: str,
        mode: str,
        dry_run: bool,
        apply_changes: bool,
        analysis_json: Path | None = None,
        yes: bool = False,
        allow_protected: bool = False,
        confirm_token: str = "",
        max_changed_files: int = 3,
        max_diff_lines: int = 120,
        run_tests: bool = False,
        skip_tests: bool = False,
        test_timeout: int = 120,
        test_commands: list[list[str]] | None = None,
        repair_on_fail: bool = False,
        max_repair_rounds: int = 1,
        repair_dry_run: bool = True,
        repair_apply: bool = False,
        repair_yes: bool = False,
        repair_max_changed_files: int = 2,
        repair_max_diff_lines: int = 80,
        llm_enabled: bool = False,
    ) -> ChangePipelineResult:
        if analysis_json is not None:
            analysis_result = load_analysis_pipeline_result(analysis_json)
        else:
            analysis_result = self.analysis_pipeline.run(
                description=task_description,
                project_path=project_path,
            )

        change_plan = self.change_planner.build(
            task=analysis_result.task,
            analysis=analysis_result.analysis,
            scope_control=analysis_result.scope_control,
        )
        protected_level = "normal"
        if any(item.protected_level == "blocked" for item in change_plan.candidate_files):
            protected_level = "blocked"
        elif any(item.protected_level == "high" for item in change_plan.candidate_files):
            protected_level = "high"

        patch_plan = self.patch_generator.build(change_plan=change_plan, dry_run=dry_run)
        patch_plan.protected_level = protected_level
        patch_apply_result = None
        change_report_paths = None
        test_pipeline_result = None
        repair_loop_result = None

        if mode == "apply-change" and apply_changes:
            patch_apply_result = PatchApplierService(project_path).apply(
                patch_plan,
                apply_changes=True,
            )
            relative_files = [
                Path(file_path).relative_to(project_path.resolve()).as_posix()
                for file_path in patch_apply_result.changed_files
            ]
            guard_result = self.diff_guard.evaluate(
                change_plan=change_plan,
                changed_files=relative_files,
                diff_text=patch_apply_result.diff_summary,
                max_changed_files=max_changed_files,
                max_diff_lines=max_diff_lines,
            )
            patch_apply_result.guard_result = guard_result

            if run_tests and not skip_tests:
                test_pipeline_result = self.test_pipeline.run(
                    project_path=project_path,
                    manual_commands=test_commands,
                    timeout_seconds=test_timeout,
                )

            change_report_paths = self.change_report_builder.build(
                task=analysis_result.task,
                change_goal=change_plan.change_goal,
                mode=mode,
                changed_files=patch_apply_result.changed_files,
                operations_summary=[
                    f"{operation.operation_type}: {operation.file_path}"
                    for operation in patch_plan.operations
                ],
                diff_summary=patch_apply_result.diff_summary,
                protected_logic=change_plan.protected_logic,
                warnings=guard_result.warnings + guard_result.errors,
                backup_id=patch_apply_result.backup_id,
                confirmation={
                    "apply": apply_changes,
                    "yes": yes,
                    "allow_protected": allow_protected,
                    "confirm_token": confirm_token,
                },
                test_summary={
                    "ran": test_pipeline_result is not None,
                    "passed": (
                        test_pipeline_result.test_run_result.passed
                        if test_pipeline_result is not None
                        else None
                    ),
                    "markdown_path": (
                        test_pipeline_result.report_markdown_path
                        if test_pipeline_result is not None
                        else None
                    ),
                    "json_path": (
                        test_pipeline_result.report_json_path
                        if test_pipeline_result is not None
                        else None
                    ),
                    "log_index_path": (
                        next(
                            (
                                item.log_index_path
                                for item in test_pipeline_result.test_run_result.results
                                if item.log_index_path
                            ),
                            None,
                        )
                        if test_pipeline_result is not None
                        else None
                    ),
                    "failure_categories": (
                        sorted(
                            {
                                item.failure_category
                                for item in test_pipeline_result.test_run_result.results
                                if item.failure_category is not None
                            }
                        )
                        if test_pipeline_result is not None
                        else []
                    ),
                },
            )

            if (
                repair_on_fail
                and test_pipeline_result is not None
                and not test_pipeline_result.test_run_result.passed
                and change_report_paths is not None
            ):
                repair_loop_result = self.repair_loop_pipeline.run(
                    project_path=project_path,
                    test_report_path=Path(test_pipeline_result.report_json_path),
                    change_report_path=change_report_paths.json_path,
                    max_rounds=max_repair_rounds,
                    repair_dry_run=repair_dry_run,
                    repair_apply=repair_apply,
                    repair_yes=repair_yes,
                    repair_max_changed_files=repair_max_changed_files,
                    repair_max_diff_lines=repair_max_diff_lines,
                    llm_enabled=llm_enabled,
                )

        return ChangePipelineResult(
            analysis_result=analysis_result,
            change_plan=change_plan,
            patch_plan=patch_plan,
            patch_apply_result=patch_apply_result,
            change_report_paths=change_report_paths,
            test_pipeline_result=test_pipeline_result,
            repair_loop_result=repair_loop_result,
        )
