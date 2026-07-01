"""Build final full-pipeline reports."""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

from app.core.models.full_task_models import FullTaskResult
from app.core.models.report import ReportPaths


class FinalReportBuilderService:
    """Write Markdown and JSON reports for the full task pipeline."""

    def __init__(self, output_root: Path | None = None) -> None:
        self.output_root = output_root or Path("outputs")

    def build(
        self,
        result: FullTaskResult,
        analysis_result: object | None = None,
        change_plan_result: object | None = None,
        patch_result: object | None = None,
        test_result: object | None = None,
        repair_result: object | None = None,
        git_result: object | None = None,
        archive_result: object | None = None,
    ) -> ReportPaths:
        reports_dir = self.output_root / "reports"
        json_dir = self.output_root / "json"
        reports_dir.mkdir(parents=True, exist_ok=True)
        json_dir.mkdir(parents=True, exist_ok=True)

        stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        markdown_path = reports_dir / f"final-task-report-{stamp}.md"
        json_path = json_dir / f"final-task-report-{stamp}.json"
        payload = {
            "result": result.model_dump(mode="json"),
            "analysis_summary": self._build_analysis_summary(analysis_result),
            "change_plan_summary": self._build_change_plan_summary(change_plan_result),
            "patch_summary": self._build_patch_summary(patch_result),
            "test_summary": self._build_test_summary(test_result),
            "repair_summary": self._build_repair_summary(repair_result),
            "git_summary": self._build_git_summary(git_result),
            "archive_summary": self._build_archive_summary(archive_result, result),
        }
        json_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        markdown_path.write_text(
            self._render_markdown(
                result=result,
                analysis_summary=payload["analysis_summary"],
                change_plan_summary=payload["change_plan_summary"],
                patch_summary=payload["patch_summary"],
                test_summary=payload["test_summary"],
                repair_summary=payload["repair_summary"],
                git_summary=payload["git_summary"],
                archive_summary=payload["archive_summary"],
            ),
            encoding="utf-8",
        )
        return ReportPaths(json_path=json_path, markdown_path=markdown_path)

    def _build_analysis_summary(self, analysis_result: object | None) -> dict[str, object]:
        if analysis_result is None:
            return {}
        analysis = getattr(analysis_result, "analysis", None)
        scope_control = getattr(analysis_result, "scope_control", None)
        report_paths = getattr(analysis_result, "report_paths", None)
        return {
            "task_type": getattr(analysis, "task_type", None),
            "related_files": [item.path for item in getattr(analysis, "related_files", [])],
            "risk_reasons": list(getattr(analysis, "risk_reasons", [])),
            "protected_logic": list(getattr(scope_control, "protected_logic", [])),
            "report_path": str(getattr(report_paths, "markdown_path", "")) or None,
            "json_path": str(getattr(report_paths, "json_path", "")) or None,
        }

    def _build_change_plan_summary(self, change_plan_result: object | None) -> dict[str, object]:
        if change_plan_result is None:
            return {}
        plan = getattr(change_plan_result, "plan", None)
        validation = getattr(change_plan_result, "validation", None)
        return {
            "plan_id": getattr(plan, "plan_id", None),
            "task_type": getattr(plan, "task_type", None),
            "global_risk_level": getattr(plan, "global_risk_level", None),
            "manual_review_required": getattr(plan, "manual_review_required", None),
            "manual_review_reasons": list(getattr(plan, "manual_review_reasons", [])),
            "allowed_files": list(getattr(plan, "allowed_files", [])),
            "protected_files": list(getattr(plan, "protected_files", [])),
            "test_commands": list(getattr(plan, "test_commands", [])),
            "blocked": getattr(validation, "blocked", None),
            "valid": getattr(validation, "valid", None),
            "warnings": list(getattr(validation, "warnings", [])),
            "errors": list(getattr(validation, "errors", [])),
            "report_path": getattr(change_plan_result, "report_path", None),
            "json_path": getattr(change_plan_result, "json_path", None),
        }

    def _build_patch_summary(self, patch_result: object | None) -> dict[str, object]:
        if patch_result is None:
            return {}
        return {
            "enabled": True,
            "status": getattr(patch_result, "status", None),
            "dry_run": getattr(patch_result, "dry_run", None),
            "applied": getattr(patch_result, "applied", None),
            "change_plan_path": getattr(patch_result, "change_plan_path", None),
            "report_path": getattr(patch_result, "report_path", None),
            "json_path": getattr(patch_result, "json_path", None),
            "changed_files": list(getattr(patch_result, "changed_files", [])),
            "blocked_files": list(getattr(patch_result, "blocked_files", [])),
            "diff_lines": getattr(patch_result, "diff_lines", None),
            "rollback_performed": getattr(patch_result, "rollback_performed", None),
            "warnings": list(getattr(patch_result, "validation_warnings", [])),
            "errors": list(getattr(patch_result, "validation_errors", [])),
        }

    def _build_test_summary(self, test_result: object | None) -> dict[str, object]:
        if test_result is None:
            return {}
        run_result = getattr(test_result, "test_run_result", None)
        results = getattr(run_result, "results", []) if run_result is not None else []
        test_plan = getattr(test_result, "test_plan", None)
        commands = [" ".join(item.command) for item in getattr(test_plan, "commands", [])]
        return {
            "passed": getattr(run_result, "passed", None),
            "commands": commands,
            "failure_categories": [
                item.failure_category for item in results if item.failure_category is not None
            ],
            "failure_summaries": [
                item.failure_summary for item in results if item.failure_summary is not None
            ],
            "report_path": getattr(test_result, "report_markdown_path", None),
            "json_path": getattr(test_result, "report_json_path", None),
            "log_index_path": next(
                (item.log_index_path for item in results if item.log_index_path),
                None,
            ),
        }

    def _build_repair_summary(self, repair_result: object | None) -> dict[str, object]:
        if repair_result is None:
            return {}
        return {
            "enabled": True,
            "final_status": getattr(repair_result, "final_status", None),
            "total_rounds": getattr(repair_result, "total_rounds", None),
            "repair_applied": getattr(repair_result, "repair_applied", None),
            "tests_finally_passed": getattr(repair_result, "tests_finally_passed", None),
            "report_path": getattr(repair_result, "report_markdown_path", None),
            "json_path": getattr(repair_result, "report_json_path", None),
        }

    def _build_git_summary(self, git_result: object | None) -> dict[str, object]:
        if git_result is None:
            return {}
        execution = getattr(git_result, "execution_summary", None)
        commit_plan = getattr(git_result, "commit_plan", None)
        workflow_paths = getattr(git_result, "workflow_report_paths", None)
        pr_paths = getattr(git_result, "pr_description_paths", None)
        return {
            "branch_created": getattr(execution, "branch_created", None),
            "branch_name": getattr(execution, "branch_name", None)
            or getattr(getattr(git_result, "branch_plan", None), "branch_name", None),
            "commit_created": getattr(execution, "commit_created", None),
            "commit_message": getattr(commit_plan, "message", None),
            "report_path": str(getattr(workflow_paths, "markdown_path", "")) or None,
            "json_path": str(getattr(workflow_paths, "json_path", "")) or None,
            "pr_draft_path": str(getattr(pr_paths, "markdown_path", "")) or None,
            "pr_draft_json_path": str(getattr(pr_paths, "json_path", "")) or None,
        }

    def _build_archive_summary(
        self,
        archive_result: object | None,
        result: FullTaskResult,
    ) -> dict[str, object]:
        task_run = getattr(archive_result, "task_run", None)
        report_path = (
            getattr(archive_result, "report_path", None) or result.archive_report_path
        )
        json_path = getattr(archive_result, "json_path", None) or result.archive_json_path
        artifact_count = (
            len(getattr(task_run, "artifacts", [])) if task_run is not None else 0
        )
        decision_count = (
            len(getattr(task_run, "decisions", [])) if task_run is not None else 0
        )
        manual_review_item_count = (
            len(getattr(task_run, "manual_review_items", []))
            if task_run is not None
            else 0
        )
        warning_count = len(result.archive_status.warnings) + len(
            getattr(archive_result, "warnings", [])
        )
        return {
            "enabled": result.archive_status.status != "skipped",
            "status": result.archive_status.status,
            "report_path": report_path,
            "json_path": json_path,
            "artifact_count": artifact_count,
            "decision_count": decision_count,
            "manual_review_item_count": manual_review_item_count,
            "warning_count": warning_count,
        }

    def _render_markdown(
        self,
        result: FullTaskResult,
        analysis_summary: dict[str, object],
        change_plan_summary: dict[str, object],
        patch_summary: dict[str, object],
        test_summary: dict[str, object],
        repair_summary: dict[str, object],
        git_summary: dict[str, object],
        archive_summary: dict[str, object],
    ) -> str:
        def render_list(items: list[str]) -> str:
            return "\n".join(f"- {item}" for item in items) if items else "- none"

        stage_rows = [
            ("analysis", result.analysis_status),
            ("change-plan", result.change_plan_status),
            ("patch", result.patch_status),
            ("test", result.test_status),
            ("repair-loop", result.repair_status),
            ("git-workflow", result.git_status),
            ("final-report", result.final_report_status),
            ("archive", result.archive_status),
        ]
        stage_table = "\n".join(
            f"| {name} | {status.status} | {status.report_path or '-'} | "
            f"{'; '.join(status.warnings) or '-'} | {('; '.join(status.errors) or '-')} |"
            for name, status in stage_rows
        )
        return (
            "# AutoCodingEngineer Final Task Report\n\n"
            "## 1. Task Overview\n"
            f"- task_description: {result.task_description}\n"
            f"- repo_path: {result.repo_path}\n"
            f"- task_id: {result.task_id}\n"
            f"- overall_status: {result.overall_status}\n\n"
            "## 2. Stage Summary\n"
            "| stage | status | report_path | warnings | errors |\n"
            "| --- | --- | --- | --- | --- |\n"
            f"{stage_table}\n\n"
            "## 3. Analysis Summary\n"
            f"- task_type: {analysis_summary.get('task_type') or 'none'}\n"
            f"- related_files:\n{render_list(analysis_summary.get('related_files', []))}\n"
            f"- risk_reasons:\n{render_list(analysis_summary.get('risk_reasons', []))}\n"
            f"- protected_logic:\n{render_list(analysis_summary.get('protected_logic', []))}\n"
            f"- analysis_report: {analysis_summary.get('report_path') or '-'}\n\n"
            "## 4. ChangePlan Summary\n"
            f"- enabled: {bool(change_plan_summary)}\n"
            f"- plan_id: {change_plan_summary.get('plan_id') or '-'}\n"
            f"- task_type: {change_plan_summary.get('task_type') or '-'}\n"
            f"- global_risk_level: {change_plan_summary.get('global_risk_level') or '-'}\n"
            f"- manual_review_required: {change_plan_summary.get('manual_review_required')}\n"
            "- blocked / valid: "
            f"{change_plan_summary.get('blocked')} / "
            f"{change_plan_summary.get('valid')}\n"
            f"- allowed_files:\n{render_list(change_plan_summary.get('allowed_files', []))}\n"
            f"- protected_files:\n{render_list(change_plan_summary.get('protected_files', []))}\n"
            f"- test_commands:\n{render_list(change_plan_summary.get('test_commands', []))}\n"
            f"- warnings:\n{render_list(change_plan_summary.get('warnings', []))}\n"
            f"- errors:\n{render_list(change_plan_summary.get('errors', []))}\n"
            f"- change_plan_report: {change_plan_summary.get('report_path') or '-'}\n\n"
            "## 5. Patch Execution Summary\n"
            f"- enabled: {bool(patch_summary)}\n"
            f"- dry_run / apply: {patch_summary.get('dry_run')} / {patch_summary.get('applied')}\n"
            f"- change_plan_path: {patch_summary.get('change_plan_path') or '-'}\n"
            f"- patch_report: {patch_summary.get('report_path') or '-'}\n"
            f"- changed_files:\n{render_list(patch_summary.get('changed_files', []))}\n"
            f"- diff_lines: {patch_summary.get('diff_lines')}\n"
            f"- blocked_files:\n{render_list(patch_summary.get('blocked_files', []))}\n"
            f"- rollback_performed: {patch_summary.get('rollback_performed')}\n"
            f"- warnings:\n{render_list(patch_summary.get('warnings', []))}\n"
            f"- errors:\n{render_list(patch_summary.get('errors', []))}\n\n"
            "## 6. Test Summary\n"
            f"- commands:\n{render_list(test_summary.get('commands', []))}\n"
            f"- passed: {test_summary.get('passed')}\n"
            f"- failure_categories:\n{render_list(test_summary.get('failure_categories', []))}\n"
            f"- failure_summaries:\n{render_list(test_summary.get('failure_summaries', []))}\n"
            f"- test_report: {test_summary.get('report_path') or '-'}\n"
            f"- test_log_index: {test_summary.get('log_index_path') or '-'}\n\n"
            "## 7. Repair Summary\n"
            f"- enabled: {bool(repair_summary)}\n"
            f"- total_rounds: {repair_summary.get('total_rounds') or '-'}\n"
            f"- final_status: {repair_summary.get('final_status') or '-'}\n"
            f"- repair_report: {repair_summary.get('report_path') or '-'}\n\n"
            "## 8. Git Summary\n"
            f"- branch_created: {git_summary.get('branch_created')}\n"
            f"- branch_name: {git_summary.get('branch_name') or '-'}\n"
            f"- commit_created: {git_summary.get('commit_created')}\n"
            f"- commit_message: {git_summary.get('commit_message') or '-'}\n"
            f"- git_workflow_report: {git_summary.get('report_path') or '-'}\n"
            f"- pr_draft: {git_summary.get('pr_draft_path') or '-'}\n\n"
            "## 9. Outputs\n"
            f"- Markdown:\n{render_list(result.generated_reports)}\n"
            f"- JSON:\n{render_list(result.generated_json_files)}\n\n"
            "## 10. TaskRun Archive Summary\n"
            f"- enabled: {archive_summary.get('enabled')}\n"
            f"- archive_status: {archive_summary.get('status') or '-'}\n"
            f"- archive_report: {archive_summary.get('report_path') or '-'}\n"
            f"- archive_json: {archive_summary.get('json_path') or '-'}\n"
            f"- artifact_count: {archive_summary.get('artifact_count') or 0}\n"
            f"- decision_count: {archive_summary.get('decision_count') or 0}\n"
            f"- manual_review_item_count: {archive_summary.get('manual_review_item_count') or 0}\n"
            f"- warning_count: {archive_summary.get('warning_count') or 0}\n\n"
            "## 11. Warnings And Errors\n"
            f"- warnings:\n{render_list(result.warnings)}\n"
            f"- errors:\n{render_list(result.errors)}\n"
        )
