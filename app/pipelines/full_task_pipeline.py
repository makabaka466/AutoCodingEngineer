"""Full local task execution pipeline."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path
from uuid import uuid4

from app.core.models.full_task_models import FullTaskResult, FullTaskStageStatus
from app.modules.final_report_builder.service import FinalReportBuilderService
from app.pipelines.analysis_pipeline import AnalysisPipeline
from app.pipelines.change_planning_pipeline import ChangePlanningPipeline
from app.pipelines.git_workflow_pipeline import GitWorkflowPipeline
from app.pipelines.protected_patch_pipeline import ProtectedPatchPipeline
from app.pipelines.repair_loop_pipeline import RepairLoopPipeline
from app.pipelines.task_run_archive_pipeline import TaskRunArchivePipeline
from app.pipelines.test_pipeline import TestPipeline


class FullTaskPipeline:
    """Orchestrate analysis, planning, patch, test, repair, git workflow, and final reporting."""

    def __init__(self) -> None:
        self.analysis_pipeline = AnalysisPipeline()
        self.change_planning_pipeline = ChangePlanningPipeline()
        self.protected_patch_pipeline = ProtectedPatchPipeline()
        self.test_pipeline = TestPipeline()
        self.repair_loop_pipeline = RepairLoopPipeline()
        self.git_workflow_pipeline = GitWorkflowPipeline()
        self.final_report_builder = FinalReportBuilderService()
        self.task_run_archive_pipeline = TaskRunArchivePipeline()

    def run(
        self,
        project_path: Path,
        task_description: str,
        skip_tests: bool = False,
        test_timeout: int = 120,
        test_commands: list[list[str]] | None = None,
        llm_enabled: bool = False,
        full_enable_change_plan: bool = False,
        full_change_plan_max_files: int = 3,
        full_change_plan_max_diff_lines: int = 120,
        full_change_plan_allowed_files: list[str] | None = None,
        full_change_plan_protected_files: list[str] | None = None,
        full_change_plan_test_commands: list[str] | None = None,
        full_change_plan_manual_review: bool = False,
        full_change_plan_risk_level: str | None = None,
        full_enable_patch: bool = False,
        full_patch_file: Path | None = None,
        full_patch_dry_run: bool = True,
        full_patch_apply: bool = False,
        full_patch_yes: bool = False,
        full_patch_auto_rollback: bool = False,
        repair_on_fail: bool = False,
        max_repair_rounds: int = 1,
        repair_dry_run: bool = False,
        repair_apply: bool = False,
        repair_yes: bool = False,
        repair_max_diff_lines: int = 80,
        repair_max_changed_files: int = 2,
        git_allowed_files: list[str] | None = None,
        git_create_branch: bool = False,
        git_branch_name: str | None = None,
        git_commit: bool = False,
        git_commit_message: str | None = None,
        git_yes: bool = False,
        full_stop_on_analysis_risk: bool = False,
        full_stop_on_test_fail: bool = False,
        full_continue_on_repair_fail: bool = False,
        full_git_on_success_only: bool = True,
        full_disable_archive: bool = False,
        full_archive_include_missing_artifacts: bool = True,
    ) -> FullTaskResult:
        result = self._build_result(project_path=project_path, task_description=task_description)
        analysis_result = None
        change_plan_result = None
        patch_result = None
        test_result = None
        repair_result = None
        git_result = None
        archive_result = None

        try:
            try:
                analysis_result = self._run_analysis(
                    result=result,
                    project_path=project_path,
                    task_description=task_description,
                    llm_enabled=llm_enabled,
                )
            except Exception as exc:  # noqa: BLE001
                self._mark_stage_failure(result.analysis_status, exc)
                result.errors.append(str(exc))
                self._block_downstream_after_analysis_failure(result)
                analysis_result = None

            analysis_risk_blocked = False
            if analysis_result is not None and full_stop_on_analysis_risk:
                risk_level = getattr(getattr(analysis_result, "analysis", None), "risk_level", "")
                if risk_level == "high":
                    analysis_risk_blocked = True
                    result.analysis_status.warnings.append(
                        "High-risk analysis result blocked downstream stages."
                    )

            if analysis_risk_blocked:
                self._block_downstream_after_analysis_risk(result)
            else:
                if full_enable_change_plan:
                    try:
                        change_plan_result = self._run_change_plan(
                            result=result,
                            project_path=project_path,
                            task_description=task_description,
                            analysis_result=analysis_result,
                            change_plan_max_files=full_change_plan_max_files,
                            change_plan_max_diff_lines=full_change_plan_max_diff_lines,
                            change_plan_allowed_files=full_change_plan_allowed_files,
                            change_plan_protected_files=full_change_plan_protected_files,
                            change_plan_test_commands=full_change_plan_test_commands,
                            change_plan_manual_review=full_change_plan_manual_review,
                            change_plan_risk_level=full_change_plan_risk_level,
                            llm_enabled=llm_enabled,
                        )
                    except Exception as exc:  # noqa: BLE001
                        self._mark_stage_failure(result.change_plan_status, exc)
                        result.errors.append(str(exc))
                        change_plan_result = None
                else:
                    result.change_plan_status.status = "skipped"
                    result.change_plan_status.warnings.append("Change plan stage not enabled.")

                # Patch is optional and runs between analysis and test
                # so later stages see patched files.
                if full_enable_patch:
                    try:
                        patch_result = self._run_patch(
                            result=result,
                            project_path=project_path,
                            task_description=task_description,
                            patch_file=full_patch_file,
                            patch_dry_run=full_patch_dry_run,
                            patch_apply=full_patch_apply,
                            patch_yes=full_patch_yes,
                            patch_auto_rollback=full_patch_auto_rollback,
                            change_plan=(
                                change_plan_result.plan
                                if change_plan_result is not None
                                else None
                            ),
                            llm_enabled=llm_enabled,
                        )
                    except Exception as exc:  # noqa: BLE001
                        self._mark_stage_failure(result.patch_status, exc)
                        result.errors.append(str(exc))
                        patch_result = None
                else:
                    result.patch_status.status = "skipped"
                    result.patch_status.warnings.append("Patch stage not enabled.")

                try:
                    test_result = self._run_test(
                        result=result,
                        project_path=project_path,
                        skip_tests=skip_tests,
                        test_commands=test_commands,
                        test_timeout=test_timeout,
                    )
                except Exception as exc:  # noqa: BLE001
                    self._mark_stage_failure(result.test_status, exc)
                    result.errors.append(str(exc))
                    test_result = None
                tests_passed = (
                    getattr(getattr(test_result, "test_run_result", None), "passed", None)
                    if test_result is not None
                    else None
                )

                if tests_passed is False and repair_on_fail:
                    try:
                        repair_result = self._run_repair(
                            result=result,
                            project_path=project_path,
                            analysis_result=analysis_result,
                            test_result=test_result,
                            max_repair_rounds=max_repair_rounds,
                            repair_dry_run=repair_dry_run,
                            repair_apply=repair_apply,
                            repair_yes=repair_yes,
                            repair_max_diff_lines=repair_max_diff_lines,
                            repair_max_changed_files=repair_max_changed_files,
                            llm_enabled=llm_enabled,
                        )
                    except Exception as exc:  # noqa: BLE001
                        self._mark_stage_failure(result.repair_status, exc)
                        result.errors.append(str(exc))
                        repair_result = None
                elif tests_passed is False:
                    result.repair_status.status = "skipped"
                    result.repair_status.warnings.append("Repair loop not enabled.")
                else:
                    result.repair_status.status = "skipped"
                    result.repair_status.warnings.append("Repair loop not needed.")

                git_block_reasons = self._collect_git_block_reasons(
                    result=result,
                    tests_passed=tests_passed,
                    full_stop_on_test_fail=full_stop_on_test_fail,
                    full_continue_on_repair_fail=full_continue_on_repair_fail,
                    full_git_on_success_only=full_git_on_success_only,
                )
                if git_block_reasons:
                    result.git_status.status = "blocked"
                    result.git_status.errors.extend(git_block_reasons)
                else:
                    try:
                        git_result = self._run_git(
                            result=result,
                            project_path=project_path,
                            task_description=task_description,
                            git_allowed_files=git_allowed_files,
                            git_create_branch=git_create_branch,
                            git_branch_name=git_branch_name,
                            git_commit=git_commit,
                            git_commit_message=git_commit_message,
                            git_yes=git_yes,
                            test_result=test_result,
                        )
                    except Exception as exc:  # noqa: BLE001
                        self._mark_stage_failure(result.git_status, exc)
                        result.errors.append(str(exc))
                        git_result = None
        except Exception as exc:  # noqa: BLE001
            result.errors.append(str(exc))

        final_report_paths = self._run_final_report(
            result=result,
            analysis_result=analysis_result,
            change_plan_result=change_plan_result,
            patch_result=patch_result,
            test_result=test_result,
            repair_result=repair_result,
            git_result=git_result,
        )
        result.final_report_path = str(final_report_paths.markdown_path)
        result.final_json_path = str(final_report_paths.json_path)
        result.final_report_status.status = "success"
        result.final_report_status.report_path = str(final_report_paths.markdown_path)
        result.final_report_status.json_path = str(final_report_paths.json_path)
        if full_disable_archive:
            result.archive_status.status = "skipped"
            result.archive_status.warnings.append("Archive stage disabled by flag.")
        else:
            try:
                archive_result = self._run_archive(
                    result=result,
                    include_missing_artifacts=full_archive_include_missing_artifacts,
                )
                result.archive_report_path = archive_result.report_path
                result.archive_json_path = archive_result.json_path
            except Exception as exc:  # noqa: BLE001
                result.archive_status.status = "failed"
                result.archive_status.finished_at = datetime.now().isoformat()
                result.archive_status.errors.append(str(exc))
                result.warnings.append(f"Archive stage failed: {exc}")
        final_report_paths = self._run_final_report(
            result=result,
            analysis_result=analysis_result,
            change_plan_result=change_plan_result,
            patch_result=patch_result,
            test_result=test_result,
            repair_result=repair_result,
            git_result=git_result,
            archive_result=archive_result,
        )
        result.final_report_path = str(final_report_paths.markdown_path)
        result.final_json_path = str(final_report_paths.json_path)
        result.final_report_status.report_path = str(final_report_paths.markdown_path)
        result.final_report_status.json_path = str(final_report_paths.json_path)
        self._collect_generated_outputs(
            result,
            repair_result=repair_result,
            git_result=git_result,
        )
        result.overall_status = self._compute_overall_status(result)
        return result

    def _build_result(self, project_path: Path, task_description: str) -> FullTaskResult:
        # Every stage gets an explicit status object so
        # partial failures can still produce a final report.
        return FullTaskResult(
            task_id=f"task-{uuid4().hex[:8]}",
            repo_path=str(project_path),
            task_description=task_description,
            analysis_status=FullTaskStageStatus(stage="analysis"),
            change_plan_status=FullTaskStageStatus(stage="change-plan"),
            patch_status=FullTaskStageStatus(stage="patch"),
            test_status=FullTaskStageStatus(stage="test"),
            repair_status=FullTaskStageStatus(stage="repair-loop"),
            git_status=FullTaskStageStatus(stage="git-workflow"),
            final_report_status=FullTaskStageStatus(stage="final-report"),
            archive_status=FullTaskStageStatus(stage="archive"),
        )

    def _run_analysis(
        self,
        result: FullTaskResult,
        project_path: Path,
        task_description: str,
        llm_enabled: bool,
    ):
        stage = result.analysis_status
        stage.status = "running"
        stage.started_at = datetime.now().isoformat()
        analysis_result = self.analysis_pipeline.run(
            description=task_description,
            project_path=project_path,
            llm_enabled=llm_enabled,
        )
        stage.status = "success"
        stage.finished_at = datetime.now().isoformat()
        stage.report_path = str(analysis_result.report_paths.markdown_path)
        stage.json_path = str(analysis_result.report_paths.json_path)
        return analysis_result

    def _run_change_plan(
        self,
        result: FullTaskResult,
        project_path: Path,
        task_description: str,
        analysis_result: object | None,
        change_plan_max_files: int,
        change_plan_max_diff_lines: int,
        change_plan_allowed_files: list[str] | None,
        change_plan_protected_files: list[str] | None,
        change_plan_test_commands: list[str] | None,
        change_plan_manual_review: bool,
        change_plan_risk_level: str | None,
        llm_enabled: bool,
    ):
        stage = result.change_plan_status
        stage.status = "running"
        stage.started_at = datetime.now().isoformat()
        change_plan_result = self.change_planning_pipeline.run(
            project_path=project_path,
            task_description=task_description,
            analysis_result=analysis_result,
            change_plan_max_files=change_plan_max_files,
            change_plan_max_diff_lines=change_plan_max_diff_lines,
            change_plan_allowed_files=change_plan_allowed_files,
            change_plan_protected_files=change_plan_protected_files,
            change_plan_test_commands=change_plan_test_commands,
            change_plan_manual_review=change_plan_manual_review,
            change_plan_risk_level=change_plan_risk_level,
            llm_enabled=llm_enabled,
        )
        stage.finished_at = datetime.now().isoformat()
        stage.report_path = change_plan_result.report_path
        stage.json_path = change_plan_result.json_path
        if change_plan_result.validation.valid:
            stage.status = "success"
        elif change_plan_result.validation.blocked:
            stage.status = "blocked"
            stage.errors.extend(change_plan_result.validation.errors)
        else:
            stage.status = "failed"
            stage.errors.extend(change_plan_result.validation.errors)
        stage.warnings.extend(change_plan_result.validation.warnings)
        return change_plan_result

    def _run_test(
        self,
        result: FullTaskResult,
        project_path: Path,
        skip_tests: bool,
        test_commands: list[list[str]] | None,
        test_timeout: int,
    ):
        stage = result.test_status
        if skip_tests:
            stage.status = "skipped"
            stage.warnings.append("Test stage skipped by flag.")
            return None
        stage.status = "running"
        stage.started_at = datetime.now().isoformat()
        test_result = self.test_pipeline.run(
            project_path=project_path,
            manual_commands=test_commands,
            timeout_seconds=test_timeout,
        )
        stage.finished_at = datetime.now().isoformat()
        stage.report_path = test_result.report_markdown_path
        stage.json_path = test_result.report_json_path
        if test_result.test_run_result.passed:
            stage.status = "success"
        else:
            stage.status = "failed"
            stage.errors.append("Test verification failed.")
        return test_result

    def _run_patch(
        self,
        result: FullTaskResult,
        project_path: Path,
        task_description: str,
        patch_file: Path | None,
        patch_dry_run: bool,
        patch_apply: bool,
        patch_yes: bool,
        patch_auto_rollback: bool,
        change_plan: object | None,
        llm_enabled: bool,
    ):
        stage = result.patch_status
        stage.status = "running"
        stage.started_at = datetime.now().isoformat()
        patch_content = None
        if patch_file and patch_file.exists():
            patch_content = patch_file.read_text(encoding="utf-8")
        # The protected patch pipeline owns planning, validation,
        # backups, rollback, and reporting.
        patch_result = self.protected_patch_pipeline.run(
            project_path=project_path,
            task_description=task_description,
            patch_content=patch_content,
            change_plan=change_plan,
            patch_dry_run=patch_dry_run,
            patch_apply=patch_apply,
            patch_yes=patch_yes,
            patch_auto_rollback=patch_auto_rollback,
            llm_enabled=llm_enabled,
        )
        stage.finished_at = datetime.now().isoformat()
        stage.report_path = patch_result.report_path
        stage.json_path = patch_result.json_path
        if patch_result.status in {"success", "dry_run"}:
            stage.status = "success"
        elif patch_result.status == "blocked":
            stage.status = "blocked"
            stage.errors.extend(patch_result.validation_errors)
        elif patch_result.status == "rolled_back":
            stage.status = "failed"
            stage.warnings.append("Patch execution rolled back after failure.")
            stage.errors.extend(patch_result.validation_errors)
        else:
            stage.status = "failed"
            stage.errors.extend(patch_result.validation_errors)
        return patch_result

    def _run_repair(
        self,
        result: FullTaskResult,
        project_path: Path,
        analysis_result: object | None,
        test_result: object,
        max_repair_rounds: int,
        repair_dry_run: bool,
        repair_apply: bool,
        repair_yes: bool,
        repair_max_diff_lines: int,
        repair_max_changed_files: int,
        llm_enabled: bool,
    ):
        stage = result.repair_status
        stage.status = "running"
        stage.started_at = datetime.now().isoformat()
        effective_dry_run = repair_dry_run or not (repair_apply and repair_yes)
        repair_result = self.repair_loop_pipeline.run(
            project_path=project_path,
            test_report_path=Path(test_result.report_json_path),
            analysis_report_path=(
                Path(analysis_result.report_paths.json_path)
                if analysis_result is not None
                else None
            ),
            max_rounds=max_repair_rounds,
            repair_dry_run=effective_dry_run,
            repair_apply=repair_apply,
            repair_yes=repair_yes,
            repair_max_diff_lines=repair_max_diff_lines,
            repair_max_changed_files=repair_max_changed_files,
            llm_enabled=llm_enabled,
        )
        stage.finished_at = datetime.now().isoformat()
        stage.report_path = repair_result.report_markdown_path
        stage.json_path = repair_result.report_json_path
        if repair_result.final_status in {"passed", "manual_required"}:
            stage.status = "success"
        elif repair_result.final_status == "blocked":
            stage.status = "blocked"
            stage.errors.append(repair_result.final_summary)
        else:
            stage.status = "failed"
            stage.errors.append(repair_result.final_summary)
        return repair_result

    def _collect_git_block_reasons(
        self,
        result: FullTaskResult,
        tests_passed: bool | None,
        full_stop_on_test_fail: bool,
        full_continue_on_repair_fail: bool,
        full_git_on_success_only: bool,
    ) -> list[str]:
        # Git stays downstream of validation stages;
        # it should never hide earlier safety failures.
        reasons: list[str] = []
        if result.test_status.status == "failed" and full_stop_on_test_fail:
            reasons.append("Git stage blocked because test stage failed.")
        if full_git_on_success_only and result.test_status.status == "failed":
            reasons.append("Git stage requires a successful test stage.")
        if (
            result.repair_status.status in {"failed", "blocked"}
            and not full_continue_on_repair_fail
        ):
            reasons.append("Git stage blocked because repair stage did not succeed.")
        if tests_passed is None and result.test_status.status == "skipped":
            reasons.append("Git stage blocked because test stage was skipped.")
        return reasons

    def _run_git(
        self,
        result: FullTaskResult,
        project_path: Path,
        task_description: str,
        git_allowed_files: list[str] | None,
        git_create_branch: bool,
        git_branch_name: str | None,
        git_commit: bool,
        git_commit_message: str | None,
        git_yes: bool,
        test_result: object | None,
    ):
        stage = result.git_status
        stage.status = "running"
        stage.started_at = datetime.now().isoformat()
        git_result = self.git_workflow_pipeline.run(
            project_path=project_path,
            task_description=task_description,
            allowed_changed_files=git_allowed_files,
            branch_name_override=git_branch_name,
            commit_message_override=git_commit_message,
            create_branch=git_create_branch,
            create_commit=git_commit,
            git_yes=git_yes,
            test_report_path=(
                Path(test_result.report_json_path) if test_result is not None else None
            ),
        )
        stage.finished_at = datetime.now().isoformat()
        stage.report_path = str(git_result.workflow_report_paths.markdown_path)
        stage.json_path = str(git_result.workflow_report_paths.json_path)
        if git_result.status_check.blocked or git_result.commit_plan.blocked:
            stage.status = "blocked"
            stage.errors.extend(
                git_result.status_check.errors + git_result.commit_plan.blocked_reasons
            )
        else:
            stage.status = "success"
        return git_result

    def _run_final_report(
        self,
        result: FullTaskResult,
        analysis_result: object | None,
        change_plan_result: object | None,
        patch_result: object | None,
        test_result: object | None,
        repair_result: object | None,
        git_result: object | None,
        archive_result: object | None = None,
    ):
        return self.final_report_builder.build(
            result=result,
            analysis_result=analysis_result,
            change_plan_result=change_plan_result,
            patch_result=patch_result,
            test_result=test_result,
            repair_result=repair_result,
            git_result=git_result,
            archive_result=archive_result,
        )

    def _run_archive(
        self,
        result: FullTaskResult,
        include_missing_artifacts: bool,
    ):
        stage = result.archive_status
        stage.status = "running"
        stage.started_at = datetime.now().isoformat()
        archive_result = self.task_run_archive_pipeline.run(
            full_result=result,
            full_result_json=Path(result.final_json_path) if result.final_json_path else None,
            include_missing_artifacts=include_missing_artifacts,
        )
        stage.finished_at = datetime.now().isoformat()
        stage.report_path = archive_result.report_path
        stage.json_path = archive_result.json_path
        stage.warnings.extend(archive_result.warnings)
        stage.errors.extend(archive_result.errors)
        stage.status = "success"
        return archive_result

    def _collect_generated_outputs(
        self,
        result: FullTaskResult,
        repair_result: object | None,
        git_result: object | None,
    ) -> None:
        # Final reports keep a flat artifact list so users can
        # inspect every generated file quickly.
        for stage in [
            result.analysis_status,
            result.change_plan_status,
            result.patch_status,
            result.test_status,
            result.repair_status,
            result.git_status,
            result.final_report_status,
            result.archive_status,
        ]:
            if stage.report_path:
                result.generated_reports.append(stage.report_path)
            if stage.json_path:
                result.generated_json_files.append(stage.json_path)
        if repair_result is not None and getattr(repair_result, "report_json_path", None):
            if repair_result.report_json_path not in result.generated_json_files:
                result.generated_json_files.append(repair_result.report_json_path)
        if git_result is not None:
            pr_markdown = str(git_result.pr_description_paths.markdown_path)
            pr_json = str(git_result.pr_description_paths.json_path)
            if pr_markdown not in result.generated_reports:
                result.generated_reports.append(pr_markdown)
            if pr_json not in result.generated_json_files:
                result.generated_json_files.append(pr_json)

    def _compute_overall_status(self, result: FullTaskResult) -> str:
        statuses = [
            result.analysis_status.status,
            result.change_plan_status.status,
            result.patch_status.status,
            result.test_status.status,
            result.repair_status.status,
            result.git_status.status,
            result.final_report_status.status,
        ]
        if all(status in {"success", "skipped"} for status in statuses):
            return "success"
        if any(status == "failed" for status in statuses):
            if any(status == "success" for status in statuses):
                return "partial_success"
            return "failed"
        if any(status == "blocked" for status in statuses):
            if any(status == "success" for status in statuses):
                return "partial_success"
            return "blocked"
        return "partial_success"

    def _mark_stage_failure(
        self,
        stage: FullTaskStageStatus,
        exc: Exception,
    ) -> None:
        # Record stage failures in-place instead of bubbling out
        # so the pipeline can still close the loop.
        stage.status = "failed"
        stage.finished_at = datetime.now().isoformat()
        stage.errors.append(str(exc))

    def _block_downstream_after_analysis_failure(self, result: FullTaskResult) -> None:
        result.change_plan_status.status = "blocked"
        result.change_plan_status.errors.append("Blocked by analysis stage failure.")
        result.test_status.status = "blocked"
        result.test_status.errors.append("Blocked by analysis stage failure.")
        result.repair_status.status = "blocked"
        result.repair_status.errors.append("Blocked by analysis stage failure.")
        result.git_status.status = "blocked"
        result.git_status.errors.append("Blocked by analysis stage failure.")

    def _block_downstream_after_analysis_risk(self, result: FullTaskResult) -> None:
        result.change_plan_status.status = "blocked"
        result.change_plan_status.errors.append("Blocked by high-risk analysis result.")
        result.test_status.status = "blocked"
        result.test_status.errors.append("Blocked by high-risk analysis result.")
        result.repair_status.status = "blocked"
        result.repair_status.errors.append("Blocked by high-risk analysis result.")
        result.git_status.status = "blocked"
        result.git_status.errors.append("Blocked by high-risk analysis result.")
