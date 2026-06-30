"""Standalone repair-loop pipeline."""

from pathlib import Path

from app.core.models.change_models import CandidateChangeFile
from app.core.models.repair_models import FailureContext, RepairLoopResult, RepairRoundResult
from app.core.models.task import Task
from app.modules.change_report_builder.service import ChangeReportBuilderService
from app.modules.diff_guard.service import DiffGuardService
from app.modules.failure_analyzer.service import FailureAnalyzerService
from app.modules.patch_applier.service import PatchApplierService
from app.modules.patch_validator.service import PatchValidatorService
from app.modules.repair_patch_generator.service import RepairPatchGeneratorService
from app.modules.repair_planner.service import RepairPlannerService
from app.modules.repair_report_builder.service import RepairReportBuilderService
from app.modules.repair_safety_policy.service import RepairSafetyPolicyService
from app.pipelines.test_pipeline import TestPipeline
from app.tools.report_loader import ReportLoader


class RepairLoopPipeline:
    """Analyze failed verification reports and build bounded repair-loop results."""

    __test__ = False

    def __init__(self) -> None:
        self.report_loader = ReportLoader()
        self.failure_analyzer = FailureAnalyzerService()
        self.repair_planner = RepairPlannerService()
        self.repair_safety_policy = RepairSafetyPolicyService()
        self.repair_patch_generator = RepairPatchGeneratorService()
        self.change_report_builder = ChangeReportBuilderService()
        self.report_builder = RepairReportBuilderService()
        self.diff_guard = DiffGuardService()
        self.test_pipeline = TestPipeline()

    def run(
        self,
        project_path: Path,
        test_report_path: Path,
        change_report_path: Path | None = None,
        analysis_report_path: Path | None = None,
        max_rounds: int = 1,
        repair_dry_run: bool = True,
        repair_apply: bool = False,
        repair_yes: bool = False,
        repair_max_changed_files: int = 2,
        repair_max_diff_lines: int = 80,
        llm_enabled: bool = False,
    ) -> RepairLoopResult:
        test_report = self.report_loader.load_test_report(test_report_path)
        change_report = (
            self.report_loader.load_change_report(change_report_path)
            if change_report_path is not None
            else None
        )
        analysis_report = (
            self.report_loader.load_analysis_report(analysis_report_path)
            if analysis_report_path is not None
            else None
        )

        context = self._build_failure_context(
            project_path=project_path,
            test_report_path=test_report_path,
            test_payload=test_report.payload or {},
            change_report_path=change_report_path,
            change_payload=(change_report.payload if change_report is not None else None) or {},
            analysis_report_path=analysis_report_path,
            analysis_payload=(
                analysis_report.payload if analysis_report is not None else None
            )
            or {},
        )
        failure_analysis = self.failure_analyzer.analyze(context, llm_enabled=llm_enabled)
        candidate_files = [
            CandidateChangeFile(
                path=item,
                reason="Derived from change report for repair loop.",
                score=0.8,
                can_modify=True,
            )
            for item in context.changed_files
        ]
        repair_plan = self.repair_planner.build(
            round_no=1,
            failure_analysis=failure_analysis,
            candidate_files=candidate_files,
            max_rounds=max_rounds,
        )
        safety_decision = self.repair_safety_policy.decide(
            failure_analysis=failure_analysis,
            repair_plan=repair_plan,
            candidate_files=candidate_files,
            max_changed_files=repair_max_changed_files,
        )

        patch_plan = None
        patch_apply_result = None
        change_report_paths = None
        test_pipeline_result = None
        final_status = "blocked"
        stopped_reason = "automatic repair blocked"
        repair_applied = False
        tests_finally_passed = False
        diff_guard_passed = None
        diff_guard_errors: list[str] = []

        if safety_decision.level == "manual_required":
            final_status = "manual_required"
            stopped_reason = "; ".join(safety_decision.reasons) or "manual confirmation required"
        elif safety_decision.level == "allow":
            patch_plan = self.repair_patch_generator.build(
                context=context,
                repair_plan=repair_plan,
                dry_run=repair_dry_run or not (repair_apply and repair_yes),
            )
            validator = PatchValidatorService(project_path)
            validation_errors: list[str] = []
            for operation in patch_plan.operations:
                validation = validator.validate_operation(
                    operation,
                    protected_level=patch_plan.protected_level,
                )
                if not validation.passed:
                    validation_errors.extend(validation.errors)
            if validation_errors:
                final_status = "blocked"
                stopped_reason = "; ".join(validation_errors)
                diff_guard_errors = validation_errors
            elif repair_dry_run or not repair_apply or not repair_yes:
                final_status = "manual_required"
                stopped_reason = "repair execution requires --repair-apply and --repair-yes"
            else:
                patch_apply_result = PatchApplierService(project_path).apply(
                    patch_plan,
                    apply_changes=True,
                )
                repair_applied = patch_apply_result.applied
                relative_files = [
                    Path(file_path).relative_to(project_path.resolve()).as_posix()
                    for file_path in patch_apply_result.changed_files
                ]
                guard_result = self.diff_guard.evaluate(
                    change_plan=self._build_guard_change_plan(candidate_files, repair_plan.goal),
                    changed_files=relative_files,
                    diff_text=patch_apply_result.diff_summary,
                    max_changed_files=repair_max_changed_files,
                    max_diff_lines=repair_max_diff_lines,
                )
                diff_guard_passed = guard_result.passed
                diff_guard_errors = list(guard_result.errors)
                if guard_result.passed:
                    test_pipeline_result = self.test_pipeline.run(project_path=project_path)
                    tests_finally_passed = test_pipeline_result.test_run_result.passed
                    final_status = "passed" if tests_finally_passed else "failed"
                    stopped_reason = (
                        "repair applied and verification passed"
                        if tests_finally_passed
                        else "repair applied but verification still failed"
                    )
                else:
                    final_status = "failed"
                    stopped_reason = "repair applied but diff guard failed"

                change_report_paths = self.change_report_builder.build(
                    task=Task(
                        description=context.task_description or repair_plan.goal,
                        project_path=project_path,
                    ),
                    change_goal=repair_plan.goal,
                    mode="repair-loop",
                    changed_files=patch_apply_result.changed_files if patch_apply_result else [],
                    operations_summary=[
                        f"{operation.operation_type}: {operation.file_path}"
                        for operation in (patch_plan.operations if patch_plan else [])
                    ],
                    diff_summary=(patch_apply_result.diff_summary if patch_apply_result else ""),
                    protected_logic=[],
                    warnings=list(diff_guard_errors),
                    backup_id=(patch_apply_result.backup_id if patch_apply_result else None),
                    confirmation={
                        "apply": repair_apply,
                        "yes": repair_yes,
                        "allow_protected": False,
                        "confirm_token": "",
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
                    },
                )

        round_result = RepairRoundResult(
            round_no=1,
            failure_analysis=failure_analysis,
            repair_plan=repair_plan,
            patch_plan_path=(
                ",".join(operation.file_path for operation in patch_plan.operations)
                if patch_plan is not None and patch_plan.operations
                else None
            ),
            patch_applied=repair_applied,
            patch_apply_result_path=(
                ",".join(patch_apply_result.changed_files)
                if patch_apply_result is not None and patch_apply_result.changed_files
                else None
            ),
            change_report_path=(
                str(change_report_paths.json_path)
                if change_report_paths is not None
                else (str(change_report_path) if change_report_path else None)
            ),
            diff_guard_passed=diff_guard_passed,
            diff_guard_errors=diff_guard_errors,
            test_report_path=(
                test_pipeline_result.report_json_path
                if test_pipeline_result is not None
                else str(test_report_path)
            ),
            tests_passed=tests_finally_passed if test_pipeline_result is not None else False,
            stopped_reason=stopped_reason,
            warnings=list(context.uncertainties) + list(safety_decision.warnings),
        )
        result = RepairLoopResult(
            task_description=context.task_description,
            project_path=str(project_path),
            max_rounds=max_rounds,
            total_rounds=1,
            final_status=final_status,
            rounds=[round_result],
            final_summary=stopped_reason,
            repair_applied=repair_applied,
            tests_finally_passed=tests_finally_passed if test_pipeline_result is not None else None,
        )
        report_paths = self.report_builder.build(result)
        result.report_markdown_path = str(report_paths.markdown_path)
        result.report_json_path = str(report_paths.json_path)
        return result

    def _build_failure_context(
        self,
        project_path: Path,
        test_report_path: Path,
        test_payload: dict,
        change_report_path: Path | None,
        change_payload: dict,
        analysis_report_path: Path | None,
        analysis_payload: dict,
    ) -> FailureContext:
        results = test_payload.get("test_run_result", {}).get("results", [])
        failed_results = [item for item in results if not item.get("passed", False)]
        first_failed = failed_results[0] if failed_results else {}
        task_payload = change_payload.get("task", {}) or analysis_payload.get("task", {})
        return FailureContext(
            task_description=task_payload.get("description"),
            project_path=str(project_path),
            analysis_report_path=str(analysis_report_path) if analysis_report_path else None,
            change_report_path=str(change_report_path) if change_report_path else None,
            test_report_path=str(test_report_path),
            log_index_path=first_failed.get("log_index_path"),
            failed_commands=[" ".join(item.get("command", [])) for item in failed_results],
            failure_categories=[
                item.get("failure_category")
                for item in failed_results
                if item.get("failure_category") is not None
            ],
            stdout_preview=first_failed.get("stdout_preview"),
            stderr_preview=first_failed.get("stderr_preview"),
            changed_files=change_payload.get("changed_files", []),
            diff_summary=change_payload.get("diff_summary"),
            uncertainties=[],
        )

    def _build_guard_change_plan(self, candidate_files: list[CandidateChangeFile], goal: str):
        from app.core.models.change_models import ChangePlan

        return ChangePlan(
            task_summary=goal,
            change_goal=goal,
            candidate_files=candidate_files,
            risk_level="low",
        )
