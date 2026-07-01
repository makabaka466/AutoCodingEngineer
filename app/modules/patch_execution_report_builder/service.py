"""Build reports for protected patch execution."""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

from app.core.models.change_plan_models import ChangePlan, PatchExecutionResult
from app.core.models.report import ReportPaths


class PatchExecutionReportBuilderService:
    """Write Markdown and JSON outputs for protected patch execution."""

    def __init__(self, output_root: Path | None = None) -> None:
        self.output_root = output_root or Path("outputs")

    def build(
        self,
        change_plan: ChangePlan | None,
        result: PatchExecutionResult,
    ) -> ReportPaths:
        reports_dir = self.output_root / "reports"
        json_dir = self.output_root / "json"
        reports_dir.mkdir(parents=True, exist_ok=True)
        json_dir.mkdir(parents=True, exist_ok=True)

        stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        markdown_path = reports_dir / f"patch-execution-report-{stamp}.md"
        json_path = json_dir / f"patch-execution-report-{stamp}.json"
        payload = {
            "change_plan": change_plan.model_dump(mode="json") if change_plan is not None else None,
            "result": result.model_dump(mode="json"),
        }
        json_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        markdown_path.write_text(
            self._render_markdown(change_plan=change_plan, result=result),
            encoding="utf-8",
        )
        return ReportPaths(json_path=json_path, markdown_path=markdown_path)

    def _render_markdown(
        self,
        change_plan: ChangePlan | None,
        result: PatchExecutionResult,
    ) -> str:
        def render_list(items: list[str]) -> str:
            return "\n".join(f"- {item}" for item in items) if items else "- none"

        backup_lines = [
            f"{item.path} -> {item.backup_path} (new={item.created_new_file})"
            for item in result.backups
        ]
        allowed_files = change_plan.allowed_files if change_plan is not None else []
        protected_files = change_plan.protected_files if change_plan is not None else []
        max_changed_files = change_plan.max_changed_files if change_plan is not None else "-"
        max_diff_lines = change_plan.max_diff_lines if change_plan is not None else "-"
        risks = change_plan.risks if change_plan is not None else []
        requires_tests = change_plan.requires_tests if change_plan is not None else True
        plan_id = change_plan.plan_id if change_plan is not None else "none"
        global_risk_level = change_plan.global_risk_level if change_plan is not None else "-"
        manual_review_required = (
            change_plan.manual_review_required if change_plan is not None else False
        )
        manual_review_reasons = (
            change_plan.manual_review_reasons if change_plan is not None else []
        )
        return (
            "# Patch Execution Report\n\n"
            "## 1. Execution Overview\n"
            f"- plan_id: {plan_id}\n"
            f"- task_id: {change_plan.task_id if change_plan is not None else 'none'}\n"
            f"- repo_path: {change_plan.repo_path if change_plan is not None else 'none'}\n"
            f"- dry_run: {result.dry_run}\n"
            f"- applied: {result.applied}\n"
            f"- status: {result.status}\n\n"
            "## 2. ChangePlan Summary\n"
            f"- global_risk_level: {global_risk_level}\n"
            f"- manual_review_required: {manual_review_required}\n"
            f"- manual_review_reasons:\n{render_list(manual_review_reasons)}\n"
            f"- allowed_files:\n{render_list(allowed_files)}\n"
            f"- protected_files:\n{render_list(protected_files)}\n"
            f"- max_changed_files: {max_changed_files}\n"
            f"- max_diff_lines: {max_diff_lines}\n"
            f"- risks:\n{render_list(risks)}\n\n"
            "## 3. File Validation\n"
            f"- changed_files:\n{render_list(result.changed_files)}\n"
            f"- blocked_files:\n{render_list(result.blocked_files)}\n\n"
            "## 4. Diff Summary\n"
            f"- diff_lines: {result.diff_lines}\n"
            f"```text\n{result.diff_summary}\n```\n\n"
            "## 5. Backups\n"
            f"{render_list(backup_lines)}\n\n"
            "## 6. Rollback\n"
            f"- rollback_performed: {result.rollback_performed}\n"
            f"- rollback_errors:\n{render_list(result.rollback_errors)}\n\n"
            "## 7. Warnings And Errors\n"
            f"- warnings:\n{render_list(result.validation_warnings)}\n"
            f"- errors:\n{render_list(result.validation_errors)}\n\n"
            "## 8. Next Steps\n"
            f"- requires_tests: {requires_tests}\n"
            f"- manual_review_suggested: {bool(result.validation_errors or result.blocked_files)}\n"
            f"- ready_for_git: {result.status in {'success', 'dry_run'}}\n"
        )
