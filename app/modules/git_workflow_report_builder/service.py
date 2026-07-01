"""Build consolidated git workflow reports."""

import json
from datetime import datetime
from pathlib import Path

from app.core.models.git_models import (
    BranchPlan,
    CommitPlan,
    GitStatusCheckResult,
    GitWorkflowExecutionSummary,
)
from app.core.models.report import ReportPaths


class GitWorkflowReportBuilderService:
    """Write Markdown and JSON summaries for git workflow planning."""

    def __init__(self, output_root: Path | None = None) -> None:
        self.output_root = output_root or Path("outputs")

    def build(
        self,
        task_description: str,
        status_check: GitStatusCheckResult,
        branch_plan: BranchPlan,
        commit_plan: CommitPlan,
        pr_description_paths: ReportPaths,
        execution_summary: GitWorkflowExecutionSummary,
    ) -> ReportPaths:
        reports_dir = self.output_root / "reports"
        json_dir = self.output_root / "json"
        reports_dir.mkdir(parents=True, exist_ok=True)
        json_dir.mkdir(parents=True, exist_ok=True)

        stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        markdown_path = reports_dir / f"git-workflow-report-{stamp}.md"
        json_path = json_dir / f"git-workflow-report-{stamp}.json"
        payload = {
            "task_description": task_description,
            "status_check": status_check.model_dump(mode="json"),
            "branch_plan": branch_plan.model_dump(mode="json"),
            "commit_plan": commit_plan.model_dump(mode="json"),
            "pr_description_paths": pr_description_paths.model_dump(mode="json"),
            "execution_summary": execution_summary.model_dump(mode="json"),
        }
        json_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        markdown_path.write_text(
            self._render_markdown(
                task_description=task_description,
                status_check=status_check,
                branch_plan=branch_plan,
                commit_plan=commit_plan,
                pr_description_paths=pr_description_paths,
                execution_summary=execution_summary,
            ),
            encoding="utf-8",
        )
        return ReportPaths(json_path=json_path, markdown_path=markdown_path)

    def _render_markdown(
        self,
        task_description: str,
        status_check: GitStatusCheckResult,
        branch_plan: BranchPlan,
        commit_plan: CommitPlan,
        pr_description_paths: ReportPaths,
        execution_summary: GitWorkflowExecutionSummary,
    ) -> str:
        def render_list(items: list[str]) -> str:
            return "\n".join(f"- {item}" for item in items) if items else "- none"

        return (
            "# Git Workflow Report\n\n"
            f"## Task\n{task_description}\n\n"
            "## Repository Status\n"
            f"- git_repo: {status_check.is_git_repo}\n"
            f"- branch: {status_check.branch_name}\n"
            f"- clean: {status_check.clean}\n"
            f"- blocked: {status_check.blocked}\n"
            f"- changed_files:\n{render_list(status_check.changed_files)}\n\n"
            "## Branch Plan\n"
            f"- branch_name: {branch_plan.branch_name}\n"
            f"- source_branch: {branch_plan.source_branch}\n\n"
            "## Commit Plan\n"
            f"- message: {commit_plan.message}\n"
            f"- blocked: {commit_plan.blocked}\n"
            f"- tests_passed: {commit_plan.tests_passed}\n"
            f"- files:\n{render_list([line[2:] for line in commit_plan.body_lines])}\n\n"
            "## Execution Summary\n"
            f"- branch_created: {execution_summary.branch_created}\n"
            f"- commit_created: {execution_summary.commit_created}\n"
            f"- commit_sha: {execution_summary.commit_sha}\n"
            f"- staged_files:\n{render_list(execution_summary.staged_files)}\n\n"
            "## PR Draft Artifacts\n"
            f"- markdown: {pr_description_paths.markdown_path}\n"
            f"- json: {pr_description_paths.json_path}\n"
        )
