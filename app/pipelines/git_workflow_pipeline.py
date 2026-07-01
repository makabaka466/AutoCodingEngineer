"""Pipeline for local Git branch, commit, and PR draft planning."""

from __future__ import annotations

import json
from pathlib import Path

from app.core.models.git_models import (
    GitWorkflowExecutionSummary,
    GitWorkflowPipelineResult,
)
from app.modules.branch_planner.service import BranchPlannerService
from app.modules.commit_message_builder.service import CommitMessageBuilderService
from app.modules.git_status_checker.service import GitStatusCheckerService
from app.modules.git_workflow_report_builder.service import GitWorkflowReportBuilderService
from app.modules.pr_description_builder.service import PRDescriptionBuilderService
from app.tools.git_tool import GitTool


class GitWorkflowPipeline:
    """Build a low-risk local Git workflow plan from current repository state."""

    def __init__(self) -> None:
        self.git_tool = GitTool()
        self.status_checker = GitStatusCheckerService(self.git_tool)
        self.branch_planner = BranchPlannerService()
        self.commit_message_builder = CommitMessageBuilderService()
        self.pr_description_builder = PRDescriptionBuilderService()
        self.report_builder = GitWorkflowReportBuilderService()

    def run(
        self,
        project_path: Path,
        task_description: str,
        allowed_changed_files: list[str] | None = None,
        branch_name_override: str | None = None,
        commit_message_override: str | None = None,
        create_branch: bool = False,
        create_commit: bool = False,
        git_yes: bool = False,
        test_report_path: Path | None = None,
        change_report_path: Path | None = None,
    ) -> GitWorkflowPipelineResult:
        if create_commit and not git_yes:
            raise ValueError("git commit execution requires --git-yes")
        if create_branch and not git_yes:
            raise ValueError("git branch execution requires --git-yes")

        effective_allowed_files = self._resolve_allowed_files(
            allowed_changed_files=allowed_changed_files,
            change_report_path=change_report_path,
        )
        tests_passed = self._load_tests_passed(test_report_path)
        status_check = self.status_checker.inspect(project_path, effective_allowed_files)
        branch_plan = self.branch_planner.build(
            task_description=task_description,
            current_branch=status_check.branch_name,
            branch_name_override=branch_name_override,
        )
        commit_plan = self.commit_message_builder.build(
            task_description=task_description,
            changed_files=status_check.changed_files,
            tests_passed=tests_passed,
            commit_message_override=commit_message_override,
        )

        execution_summary = GitWorkflowExecutionSummary(git_yes=git_yes)
        if create_branch and not status_check.blocked:
            current_branch = status_check.branch_name
            if current_branch != branch_plan.branch_name:
                created_branch = self.git_tool.create_branch(project_path, branch_plan.branch_name)
                execution_summary.branch_created = True
                execution_summary.branch_name = created_branch
            else:
                execution_summary.branch_name = current_branch

        if create_commit:
            if status_check.blocked:
                raise ValueError("git commit execution is blocked by repository status.")
            if commit_plan.blocked:
                raise ValueError("; ".join(commit_plan.blocked_reasons))
            staged_files = self.git_tool.stage_files(project_path, status_check.changed_files)
            commit_sha = self.git_tool.commit(project_path, commit_plan.message)
            execution_summary.commit_created = True
            execution_summary.commit_sha = commit_sha
            execution_summary.staged_files = staged_files

        pr_description_paths = self.pr_description_builder.build(
            task_description=task_description,
            branch_name=execution_summary.branch_name or branch_plan.branch_name,
            commit_message=commit_plan.message,
            changed_files=status_check.changed_files,
            tests_passed=tests_passed,
            change_summary=self._load_change_summary(change_report_path),
        )
        workflow_report_paths = self.report_builder.build(
            task_description=task_description,
            status_check=status_check,
            branch_plan=branch_plan,
            commit_plan=commit_plan,
            pr_description_paths=pr_description_paths,
            execution_summary=execution_summary,
        )
        return GitWorkflowPipelineResult(
            project_path=project_path,
            task_description=task_description,
            status_check=status_check,
            branch_plan=branch_plan,
            commit_plan=commit_plan,
            pr_description_paths=pr_description_paths,
            workflow_report_paths=workflow_report_paths,
            execution_summary=execution_summary,
        )

    def _resolve_allowed_files(
        self,
        allowed_changed_files: list[str] | None,
        change_report_path: Path | None,
    ) -> list[str] | None:
        if allowed_changed_files:
            return allowed_changed_files
        if change_report_path is None or not change_report_path.exists():
            return None
        payload = json.loads(change_report_path.read_text(encoding="utf-8"))
        return payload.get("changed_files") or None

    def _load_tests_passed(self, test_report_path: Path | None) -> bool | None:
        if test_report_path is None or not test_report_path.exists():
            return None
        payload = json.loads(test_report_path.read_text(encoding="utf-8"))
        ci_summary = payload.get("ci_summary", {})
        if "passed" in ci_summary:
            return bool(ci_summary["passed"])
        test_run_result = payload.get("test_run_result", {})
        if "passed" in test_run_result:
            return bool(test_run_result["passed"])
        return None

    def _load_change_summary(self, change_report_path: Path | None) -> str:
        if change_report_path is None or not change_report_path.exists():
            return ""
        payload = json.loads(change_report_path.read_text(encoding="utf-8"))
        change_goal = payload.get("change_goal", "")
        changed_files = payload.get("changed_files", [])
        if not change_goal and not changed_files:
            return ""
        return f"{change_goal}; changed_files={', '.join(changed_files)}"
