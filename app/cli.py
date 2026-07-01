"""CLI entrypoint module."""

import shlex
from pathlib import Path

import typer

from app.config import get_settings
from app.pipelines.analysis_pipeline import AnalysisPipeline
from app.pipelines.change_pipeline import ChangePipeline
from app.pipelines.change_planning_pipeline import ChangePlanningPipeline
from app.pipelines.full_task_pipeline import FullTaskPipeline
from app.pipelines.git_workflow_pipeline import GitWorkflowPipeline
from app.pipelines.protected_patch_pipeline import ProtectedPatchPipeline
from app.pipelines.repair_loop_pipeline import RepairLoopPipeline
from app.pipelines.task_run_archive_pipeline import TaskRunArchivePipeline
from app.pipelines.test_pipeline import TestPipeline

app = typer.Typer(help="Analyze local repositories and generate structured task reports.")
PROJECT_PATH_OPTION = typer.Option(..., "--project-path", "--repo", exists=True, file_okay=False)
TASK_OPTION = typer.Option("", "--task")
TOP_K_OPTION = typer.Option(None, "--top-k", min=1)
CONTEXT_LINES_OPTION = typer.Option(None, "--context-lines", min=0)
OUTPUT_DIR_OPTION = typer.Option(None, "--output-dir")
INCLUDE_SNIPPETS_OPTION = typer.Option(True, "--include-snippets/--no-snippets")
MODE_OPTION = typer.Option("analyze", "--mode")
DRY_RUN_OPTION = typer.Option(False, "--dry-run")
APPLY_OPTION = typer.Option(False, "--apply")
ANALYSIS_JSON_OPTION = typer.Option(None, "--analysis-json")
YES_OPTION = typer.Option(False, "--yes")
ALLOW_PROTECTED_OPTION = typer.Option(False, "--allow-protected")
CONFIRM_TOKEN_OPTION = typer.Option("", "--confirm-token")
MAX_CHANGED_FILES_OPTION = typer.Option(3, "--max-changed-files", min=1)
MAX_DIFF_LINES_OPTION = typer.Option(120, "--max-diff-lines", min=1)
RUN_TESTS_OPTION = typer.Option(False, "--run-tests")
SKIP_TESTS_OPTION = typer.Option(False, "--skip-tests")
TEST_TIMEOUT_OPTION = typer.Option(120, "--test-timeout", min=1)
TEST_COMMAND_OPTION = typer.Option([], "--test-command")
LLM_OPTION = typer.Option(False, "--llm")
NO_LLM_OPTION = typer.Option(False, "--no-llm")
OLLAMA_MODEL_OPTION = typer.Option(None, "--ollama-model")
OLLAMA_BASE_URL_OPTION = typer.Option(None, "--ollama-base-url")
REPAIR_ON_FAIL_OPTION = typer.Option(False, "--repair-on-fail")
MAX_REPAIR_ROUNDS_OPTION = typer.Option(1, "--max-repair-rounds", min=1)
REPAIR_DRY_RUN_OPTION = typer.Option(False, "--repair-dry-run")
REPAIR_APPLY_OPTION = typer.Option(False, "--repair-apply")
REPAIR_YES_OPTION = typer.Option(False, "--repair-yes")
REPAIR_MAX_DIFF_LINES_OPTION = typer.Option(80, "--repair-max-diff-lines", min=1)
REPAIR_MAX_CHANGED_FILES_OPTION = typer.Option(2, "--repair-max-changed-files", min=1)
TEST_REPORT_OPTION = typer.Option(None, "--test-report")
CHANGE_REPORT_OPTION = typer.Option(None, "--change-report")
REPORT_ANALYSIS_OPTION = typer.Option(None, "--analysis-report")
GIT_ALLOWED_FILE_OPTION = typer.Option([], "--git-allowed-file")
GIT_CREATE_BRANCH_OPTION = typer.Option(False, "--git-create-branch")
GIT_BRANCH_NAME_OPTION = typer.Option(None, "--git-branch-name")
GIT_COMMIT_OPTION = typer.Option(False, "--git-commit")
GIT_COMMIT_MESSAGE_OPTION = typer.Option(None, "--git-commit-message")
GIT_YES_OPTION = typer.Option(False, "--git-yes")
FULL_STOP_ON_ANALYSIS_RISK_OPTION = typer.Option(False, "--full-stop-on-analysis-risk")
FULL_STOP_ON_TEST_FAIL_OPTION = typer.Option(False, "--full-stop-on-test-fail")
FULL_CONTINUE_ON_REPAIR_FAIL_OPTION = typer.Option(
    False,
    "--full-continue-on-repair-fail",
)
FULL_GIT_ON_SUCCESS_ONLY_OPTION = typer.Option(
    True,
    "--full-git-on-success-only/--full-git-even-on-failure",
)
PATCH_FILE_OPTION = typer.Option(None, "--patch-file")
CHANGE_PLAN_FILE_OPTION = typer.Option(None, "--change-plan-file")
PATCH_DRY_RUN_OPTION = typer.Option(False, "--patch-dry-run")
PATCH_APPLY_OPTION = typer.Option(False, "--patch-apply")
PATCH_YES_OPTION = typer.Option(False, "--patch-yes")
PATCH_AUTO_ROLLBACK_OPTION = typer.Option(False, "--patch-auto-rollback")
PATCH_MAX_DIFF_LINES_OPTION = typer.Option(None, "--patch-max-diff-lines", min=1)
PATCH_MAX_CHANGED_FILES_OPTION = typer.Option(None, "--patch-max-changed-files", min=1)
PATCH_ALLOWED_FILE_OPTION = typer.Option([], "--patch-allowed-file")
PATCH_PROTECTED_FILE_OPTION = typer.Option([], "--patch-protected-file")
FULL_ENABLE_PATCH_OPTION = typer.Option(False, "--full-enable-patch")
FULL_PATCH_FILE_OPTION = typer.Option(None, "--full-patch-file")
FULL_PATCH_DRY_RUN_OPTION = typer.Option(False, "--full-patch-dry-run")
FULL_PATCH_APPLY_OPTION = typer.Option(False, "--full-patch-apply")
FULL_PATCH_YES_OPTION = typer.Option(False, "--full-patch-yes")
FULL_PATCH_AUTO_ROLLBACK_OPTION = typer.Option(False, "--full-patch-auto-rollback")
CHANGE_PLAN_MAX_FILES_OPTION = typer.Option(3, "--change-plan-max-files", min=1)
CHANGE_PLAN_MAX_DIFF_LINES_OPTION = typer.Option(120, "--change-plan-max-diff-lines", min=1)
CHANGE_PLAN_ALLOWED_FILE_OPTION = typer.Option([], "--change-plan-allowed-file")
CHANGE_PLAN_PROTECTED_FILE_OPTION = typer.Option([], "--change-plan-protected-file")
CHANGE_PLAN_TEST_COMMAND_OPTION = typer.Option([], "--change-plan-test-command")
CHANGE_PLAN_MANUAL_REVIEW_OPTION = typer.Option(False, "--change-plan-manual-review")
CHANGE_PLAN_RISK_LEVEL_OPTION = typer.Option(None, "--change-plan-risk-level")
FULL_ENABLE_CHANGE_PLAN_OPTION = typer.Option(False, "--full-enable-change-plan")
FULL_CHANGE_PLAN_MAX_FILES_OPTION = typer.Option(3, "--full-change-plan-max-files", min=1)
FULL_CHANGE_PLAN_MAX_DIFF_LINES_OPTION = typer.Option(
    120,
    "--full-change-plan-max-diff-lines",
    min=1,
)
FULL_CHANGE_PLAN_ALLOWED_FILE_OPTION = typer.Option([], "--full-change-plan-allowed-file")
FULL_CHANGE_PLAN_PROTECTED_FILE_OPTION = typer.Option(
    [],
    "--full-change-plan-protected-file",
)
FULL_CHANGE_PLAN_TEST_COMMAND_OPTION = typer.Option([], "--full-change-plan-test-command")
FULL_CHANGE_PLAN_MANUAL_REVIEW_OPTION = typer.Option(
    False,
    "--full-change-plan-manual-review",
)
FULL_CHANGE_PLAN_RISK_LEVEL_OPTION = typer.Option(None, "--full-change-plan-risk-level")
FULL_RESULT_JSON_OPTION = typer.Option(None, "--full-result-json")
ARCHIVE_INCLUDE_MISSING_OPTION = typer.Option(
    True,
    "--archive-include-missing-artifacts/--archive-skip-missing-artifacts",
)
ARCHIVE_DISABLED_OPTION = typer.Option(False, "--archive-disabled")
FULL_DISABLE_ARCHIVE_OPTION = typer.Option(False, "--full-disable-archive")
FULL_ARCHIVE_INCLUDE_MISSING_OPTION = typer.Option(
    True,
    "--full-archive-include-missing-artifacts/--full-archive-skip-missing-artifacts",
)


def _parse_test_commands(raw_commands: list[str]) -> list[list[str]]:
    # Keep CLI parsing separate from pipeline logic so every mode receives the same shape.
    return [shlex.split(item) for item in raw_commands if item.strip()]


@app.command()
def main(
    project_path: Path = PROJECT_PATH_OPTION,
    task: str = TASK_OPTION,
    top_k: int | None = TOP_K_OPTION,
    context_lines: int | None = CONTEXT_LINES_OPTION,
    output_dir: Path | None = OUTPUT_DIR_OPTION,
    include_snippets: bool = INCLUDE_SNIPPETS_OPTION,
    mode: str = MODE_OPTION,
    dry_run: bool = DRY_RUN_OPTION,
    apply: bool = APPLY_OPTION,
    analysis_json: Path | None = ANALYSIS_JSON_OPTION,
    yes: bool = YES_OPTION,
    allow_protected: bool = ALLOW_PROTECTED_OPTION,
    confirm_token: str = CONFIRM_TOKEN_OPTION,
    max_changed_files: int = MAX_CHANGED_FILES_OPTION,
    max_diff_lines: int = MAX_DIFF_LINES_OPTION,
    run_tests: bool = RUN_TESTS_OPTION,
    skip_tests: bool = SKIP_TESTS_OPTION,
    test_timeout: int = TEST_TIMEOUT_OPTION,
    test_command: list[str] = TEST_COMMAND_OPTION,
    llm: bool = LLM_OPTION,
    no_llm: bool = NO_LLM_OPTION,
    ollama_model: str | None = OLLAMA_MODEL_OPTION,
    ollama_base_url: str | None = OLLAMA_BASE_URL_OPTION,
    repair_on_fail: bool = REPAIR_ON_FAIL_OPTION,
    max_repair_rounds: int = MAX_REPAIR_ROUNDS_OPTION,
    repair_dry_run: bool = REPAIR_DRY_RUN_OPTION,
    repair_apply: bool = REPAIR_APPLY_OPTION,
    repair_yes: bool = REPAIR_YES_OPTION,
    repair_max_diff_lines: int = REPAIR_MAX_DIFF_LINES_OPTION,
    repair_max_changed_files: int = REPAIR_MAX_CHANGED_FILES_OPTION,
    test_report: Path | None = TEST_REPORT_OPTION,
    change_report: Path | None = CHANGE_REPORT_OPTION,
    analysis_report: Path | None = REPORT_ANALYSIS_OPTION,
    git_allowed_file: list[str] = GIT_ALLOWED_FILE_OPTION,
    git_create_branch: bool = GIT_CREATE_BRANCH_OPTION,
    git_branch_name: str | None = GIT_BRANCH_NAME_OPTION,
    git_commit: bool = GIT_COMMIT_OPTION,
    git_commit_message: str | None = GIT_COMMIT_MESSAGE_OPTION,
    git_yes: bool = GIT_YES_OPTION,
    full_stop_on_analysis_risk: bool = FULL_STOP_ON_ANALYSIS_RISK_OPTION,
    full_stop_on_test_fail: bool = FULL_STOP_ON_TEST_FAIL_OPTION,
    full_continue_on_repair_fail: bool = FULL_CONTINUE_ON_REPAIR_FAIL_OPTION,
    full_git_on_success_only: bool = FULL_GIT_ON_SUCCESS_ONLY_OPTION,
    patch_file: Path | None = PATCH_FILE_OPTION,
    change_plan_file: Path | None = CHANGE_PLAN_FILE_OPTION,
    patch_dry_run: bool = PATCH_DRY_RUN_OPTION,
    patch_apply: bool = PATCH_APPLY_OPTION,
    patch_yes: bool = PATCH_YES_OPTION,
    patch_auto_rollback: bool = PATCH_AUTO_ROLLBACK_OPTION,
    patch_max_diff_lines: int | None = PATCH_MAX_DIFF_LINES_OPTION,
    patch_max_changed_files: int | None = PATCH_MAX_CHANGED_FILES_OPTION,
    patch_allowed_file: list[str] = PATCH_ALLOWED_FILE_OPTION,
    patch_protected_file: list[str] = PATCH_PROTECTED_FILE_OPTION,
    full_enable_patch: bool = FULL_ENABLE_PATCH_OPTION,
    full_patch_file: Path | None = FULL_PATCH_FILE_OPTION,
    full_patch_dry_run: bool = FULL_PATCH_DRY_RUN_OPTION,
    full_patch_apply: bool = FULL_PATCH_APPLY_OPTION,
    full_patch_yes: bool = FULL_PATCH_YES_OPTION,
    full_patch_auto_rollback: bool = FULL_PATCH_AUTO_ROLLBACK_OPTION,
    change_plan_max_files: int = CHANGE_PLAN_MAX_FILES_OPTION,
    change_plan_max_diff_lines: int = CHANGE_PLAN_MAX_DIFF_LINES_OPTION,
    change_plan_allowed_file: list[str] = CHANGE_PLAN_ALLOWED_FILE_OPTION,
    change_plan_protected_file: list[str] = CHANGE_PLAN_PROTECTED_FILE_OPTION,
    change_plan_test_command: list[str] = CHANGE_PLAN_TEST_COMMAND_OPTION,
    change_plan_manual_review: bool = CHANGE_PLAN_MANUAL_REVIEW_OPTION,
    change_plan_risk_level: str | None = CHANGE_PLAN_RISK_LEVEL_OPTION,
    full_enable_change_plan: bool = FULL_ENABLE_CHANGE_PLAN_OPTION,
    full_change_plan_max_files: int = FULL_CHANGE_PLAN_MAX_FILES_OPTION,
    full_change_plan_max_diff_lines: int = FULL_CHANGE_PLAN_MAX_DIFF_LINES_OPTION,
    full_change_plan_allowed_file: list[str] = FULL_CHANGE_PLAN_ALLOWED_FILE_OPTION,
    full_change_plan_protected_file: list[str] = FULL_CHANGE_PLAN_PROTECTED_FILE_OPTION,
    full_change_plan_test_command: list[str] = FULL_CHANGE_PLAN_TEST_COMMAND_OPTION,
    full_change_plan_manual_review: bool = FULL_CHANGE_PLAN_MANUAL_REVIEW_OPTION,
    full_change_plan_risk_level: str | None = FULL_CHANGE_PLAN_RISK_LEVEL_OPTION,
    full_result_json: Path | None = FULL_RESULT_JSON_OPTION,
    archive_include_missing_artifacts: bool = ARCHIVE_INCLUDE_MISSING_OPTION,
    archive_disabled: bool = ARCHIVE_DISABLED_OPTION,
    full_disable_archive: bool = FULL_DISABLE_ARCHIVE_OPTION,
    full_archive_include_missing_artifacts: bool = FULL_ARCHIVE_INCLUDE_MISSING_OPTION,
) -> None:
    """Run the requested workflow and print output file paths."""
    settings = get_settings()
    if top_k is not None:
        settings.top_k = top_k
    if context_lines is not None:
        settings.context_lines = context_lines
    if output_dir is not None:
        settings.output_dir = output_dir
    settings.include_snippets = include_snippets
    if ollama_model is not None:
        settings.ollama_model = ollama_model
    if ollama_base_url is not None:
        settings.ollama_base_url = ollama_base_url
    manual_test_commands = _parse_test_commands(test_command)
    llm_enabled = settings.llm_enabled
    if llm:
        llm_enabled = True
    if no_llm:
        llm_enabled = False

    if mode == "analyze":
        if not task:
            raise typer.BadParameter("analyze mode requires --task")
        result = AnalysisPipeline().run(
            description=task,
            project_path=project_path,
            llm_enabled=llm_enabled,
        )
        typer.echo("Analysis completed.")
        typer.echo(f"Markdown report: {result.report_paths.markdown_path}")
        typer.echo(f"JSON result: {result.report_paths.json_path}")
        return

    if mode == "change-plan":
        if not task and analysis_json is None:
            raise typer.BadParameter("change-plan mode requires --task or --analysis-json")
        result = ChangePlanningPipeline().run(
            project_path=project_path,
            task_description=task or None,
            analysis_json=analysis_json,
            change_plan_max_files=change_plan_max_files,
            change_plan_max_diff_lines=change_plan_max_diff_lines,
            change_plan_allowed_files=change_plan_allowed_file or None,
            change_plan_protected_files=change_plan_protected_file or None,
            change_plan_test_commands=change_plan_test_command or None,
            change_plan_manual_review=change_plan_manual_review,
            change_plan_risk_level=change_plan_risk_level,
            llm_enabled=llm_enabled,
        )
        typer.echo("Change planning completed.")
        typer.echo(f"Plan ID: {result.plan.plan_id}")
        typer.echo(f"Blocked: {result.validation.blocked}")
        typer.echo(f"Manual review required: {result.validation.manual_review_required}")
        typer.echo(f"Markdown report: {result.report_path}")
        typer.echo(f"JSON result: {result.json_path}")
        return

    if mode == "test":
        result = TestPipeline().run(
            project_path=project_path,
            manual_commands=manual_test_commands or None,
            timeout_seconds=test_timeout,
        )
        if result.test_run_result.total_commands == 0:
            typer.echo(
                "No safe test commands were planned. "
                "Check project detection or --test-command."
            )
            raise typer.Exit(code=2)
        typer.echo("Test verification completed.")
        typer.echo(f"Markdown report: {result.report_markdown_path}")
        typer.echo(f"JSON result: {result.report_json_path}")
        typer.echo(f"Passed: {result.test_run_result.passed}")
        return

    if mode == "archive":
        if archive_disabled:
            typer.echo("archive mode is disabled by flag")
            raise typer.Exit(code=2)
        if full_result_json is None:
            raise typer.BadParameter("archive mode requires --full-result-json")
        result = TaskRunArchivePipeline().run(
            full_result_json=full_result_json,
            include_missing_artifacts=archive_include_missing_artifacts,
        )
        typer.echo("Task run archive completed.")
        typer.echo(f"Archive report: {result.report_path}")
        typer.echo(f"Archive JSON: {result.json_path}")
        typer.echo(f"Artifact index: {result.artifact_index_path}")
        return

    if mode == "repair-loop":
        if test_report is None:
            raise typer.BadParameter("repair-loop mode requires --test-report")
        result = RepairLoopPipeline().run(
            project_path=project_path,
            test_report_path=test_report,
            change_report_path=change_report,
            analysis_report_path=analysis_report,
            max_rounds=max_repair_rounds,
            repair_dry_run=repair_dry_run,
            repair_apply=repair_apply,
            repair_yes=repair_yes,
            repair_max_changed_files=repair_max_changed_files,
            repair_max_diff_lines=repair_max_diff_lines,
            llm_enabled=llm_enabled,
        )
        typer.echo("Repair loop completed.")
        typer.echo(f"Markdown report: {result.report_markdown_path}")
        typer.echo(f"JSON report: {result.report_json_path}")
        typer.echo(f"Final status: {result.final_status}")
        return

    if mode == "git-workflow":
        if not task:
            raise typer.BadParameter("git-workflow mode requires --task")
        if git_commit and not git_yes:
            typer.echo("git-workflow commit requires --git-yes")
            raise typer.Exit(code=2)
        if git_create_branch and not git_yes:
            typer.echo("git-workflow branch creation requires --git-yes")
            raise typer.Exit(code=2)
        result = GitWorkflowPipeline().run(
            project_path=project_path,
            task_description=task,
            allowed_changed_files=git_allowed_file or None,
            branch_name_override=git_branch_name,
            commit_message_override=git_commit_message,
            create_branch=git_create_branch,
            create_commit=git_commit,
            git_yes=git_yes,
            test_report_path=test_report,
            change_report_path=change_report,
        )
        typer.echo("Git workflow completed.")
        typer.echo(f"Branch plan: {result.branch_plan.branch_name}")
        typer.echo(f"Commit plan: {result.commit_plan.message}")
        typer.echo(f"PR draft: {result.pr_description_paths.markdown_path}")
        typer.echo(f"Workflow report: {result.workflow_report_paths.markdown_path}")
        return

    if mode == "full":
        # Full mode is the orchestration entrypoint: it delegates all stage work to the pipeline.
        if not task:
            raise typer.BadParameter("full mode requires --task")
        result = FullTaskPipeline().run(
            project_path=project_path,
            task_description=task,
            skip_tests=skip_tests,
            test_timeout=test_timeout,
            test_commands=manual_test_commands or None,
            llm_enabled=llm_enabled,
            full_enable_change_plan=full_enable_change_plan,
            full_change_plan_max_files=full_change_plan_max_files,
            full_change_plan_max_diff_lines=full_change_plan_max_diff_lines,
            full_change_plan_allowed_files=full_change_plan_allowed_file or None,
            full_change_plan_protected_files=full_change_plan_protected_file or None,
            full_change_plan_test_commands=full_change_plan_test_command or None,
            full_change_plan_manual_review=full_change_plan_manual_review,
            full_change_plan_risk_level=full_change_plan_risk_level,
            full_enable_patch=full_enable_patch,
            full_patch_file=full_patch_file,
            full_patch_dry_run=full_patch_dry_run,
            full_patch_apply=full_patch_apply,
            full_patch_yes=full_patch_yes,
            full_patch_auto_rollback=full_patch_auto_rollback,
            repair_on_fail=repair_on_fail,
            max_repair_rounds=max_repair_rounds,
            repair_dry_run=repair_dry_run,
            repair_apply=repair_apply,
            repair_yes=repair_yes,
            repair_max_diff_lines=repair_max_diff_lines,
            repair_max_changed_files=repair_max_changed_files,
            git_allowed_files=git_allowed_file or None,
            git_create_branch=git_create_branch,
            git_branch_name=git_branch_name,
            git_commit=git_commit,
            git_commit_message=git_commit_message,
            git_yes=git_yes,
            full_stop_on_analysis_risk=full_stop_on_analysis_risk,
            full_stop_on_test_fail=full_stop_on_test_fail,
            full_continue_on_repair_fail=full_continue_on_repair_fail,
            full_git_on_success_only=full_git_on_success_only,
            full_disable_archive=full_disable_archive,
            full_archive_include_missing_artifacts=full_archive_include_missing_artifacts,
        )
        typer.echo("Full task pipeline completed.")
        typer.echo(f"Overall status: {result.overall_status}")
        typer.echo(f"Final report: {result.final_report_path}")
        typer.echo(f"Final JSON: {result.final_json_path}")
        archive_report_path = getattr(result, "archive_report_path", None)
        archive_json_path = getattr(result, "archive_json_path", None)
        if archive_report_path:
            typer.echo(f"Archive report: {archive_report_path}")
        if archive_json_path:
            typer.echo(f"Archive JSON: {archive_json_path}")
        return

    if mode == "patch":
        # Patch mode stays conservative by default.
        # Real writes are still gated inside the pipeline.
        patch_content = None
        if patch_file and patch_file.exists():
            patch_content = patch_file.read_text(encoding="utf-8")
        result = ProtectedPatchPipeline().run(
            project_path=project_path,
            task_description=task or None,
            patch_content=patch_content,
            change_plan_file=change_plan_file,
            patch_dry_run=patch_dry_run or not (patch_apply and patch_yes),
            patch_apply=patch_apply,
            patch_yes=patch_yes,
            patch_auto_rollback=patch_auto_rollback,
            patch_max_diff_lines=patch_max_diff_lines,
            patch_max_changed_files=patch_max_changed_files,
            patch_allowed_files=patch_allowed_file or None,
            patch_protected_files=patch_protected_file or None,
            llm_enabled=llm_enabled,
        )
        typer.echo("Protected patch pipeline completed.")
        typer.echo(f"Patch status: {result.status}")
        typer.echo(f"Patch report: {result.report_path}")
        typer.echo(f"Patch JSON: {result.json_path}")
        return

    if mode == "apply-change" and not apply:
        typer.echo("apply-change requires an explicit --apply flag")
        raise typer.Exit(code=2)

    if not task and analysis_json is None:
        raise typer.BadParameter("change modes require --task or --analysis-json")

    if mode == "apply-change" and not yes and not confirm_token:
        typer.echo("apply-change requires --yes or --confirm-token")
        raise typer.Exit(code=2)

    if mode == "apply-change" and allow_protected and not confirm_token:
        typer.echo("high protected changes require --confirm-token")
        raise typer.Exit(code=2)

    result = ChangePipeline().run(
        project_path=project_path,
        task_description=task,
        mode=mode,
        dry_run=True if mode == "plan-change" else dry_run,
        apply_changes=apply,
        analysis_json=analysis_json,
        yes=yes,
        allow_protected=allow_protected,
        confirm_token=confirm_token,
        max_changed_files=max_changed_files,
        max_diff_lines=max_diff_lines,
        run_tests=run_tests,
        skip_tests=skip_tests,
        test_timeout=test_timeout,
        test_commands=manual_test_commands or None,
        repair_on_fail=repair_on_fail,
        max_repair_rounds=max_repair_rounds,
        repair_dry_run=repair_dry_run,
        repair_apply=repair_apply,
        repair_yes=repair_yes,
        repair_max_changed_files=repair_max_changed_files,
        repair_max_diff_lines=repair_max_diff_lines,
        llm_enabled=llm_enabled,
    )
    candidate_count = len(result.change_plan.candidate_files) if result.change_plan else 0
    operation_count = len(result.patch_plan.operations) if result.patch_plan else 0
    typer.echo("Change plan generated.")
    typer.echo(f"Candidate files: {candidate_count}")
    typer.echo(f"Patch operations: {operation_count}")
    if result.test_pipeline_result is not None:
        typer.echo(f"Tests passed: {result.test_pipeline_result.test_run_result.passed}")
        typer.echo(f"Test report: {result.test_pipeline_result.report_markdown_path}")
    if result.repair_loop_result is not None:
        typer.echo(f"Repair loop status: {result.repair_loop_result.final_status}")
        typer.echo(f"Repair loop report: {result.repair_loop_result.report_markdown_path}")
