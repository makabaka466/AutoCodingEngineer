import json
from pathlib import Path

from app.core.models.git_models import (
    BranchPlan,
    CommitPlan,
    GitStatusCheckResult,
    GitWorkflowExecutionSummary,
)
from app.core.models.report import ReportPaths
from app.modules.git_workflow_report_builder.service import GitWorkflowReportBuilderService


def test_git_workflow_report_builder_writes_markdown_and_json(tmp_path: Path) -> None:
    service = GitWorkflowReportBuilderService(output_root=tmp_path / "outputs")

    report_paths = service.build(
        task_description="Fix upload service transaction bug",
        status_check=GitStatusCheckResult(
            is_git_repo=True,
            branch_name="main",
            changed_files=["src/upload_service.py"],
        ),
        branch_plan=BranchPlan(
            branch_name="fix/upload-service-transaction-bug",
            source_branch="main",
        ),
        commit_plan=CommitPlan(
            message="fix: upload-service-transaction-bug",
            commit_type="fix",
            subject="upload-service-transaction-bug",
            body_lines=["- src/upload_service.py"],
            tests_passed=True,
        ),
        pr_description_paths=ReportPaths(
            json_path=tmp_path / "outputs" / "json" / "pr.json",
            markdown_path=tmp_path / "outputs" / "reports" / "pr.md",
        ),
        execution_summary=GitWorkflowExecutionSummary(),
    )

    assert report_paths.markdown_path.exists()
    payload = json.loads(report_paths.json_path.read_text(encoding="utf-8"))
    assert payload["branch_plan"]["branch_name"] == "fix/upload-service-transaction-bug"
