from pathlib import Path

from app.core.models.full_task_models import FullTaskResult, FullTaskStageStatus
from app.modules.final_report_builder.service import FinalReportBuilderService


def test_final_report_builder_writes_markdown_and_json(tmp_path: Path) -> None:
    service = FinalReportBuilderService(output_root=tmp_path / "outputs")
    result = FullTaskResult(
        task_id="task-demo",
        repo_path=str(tmp_path),
        task_description="Fix upload service regression",
        overall_status="partial_success",
        analysis_status=FullTaskStageStatus(
            stage="analysis",
            status="success",
            report_path="outputs/reports/analysis.md",
            json_path="outputs/json/analysis.json",
        ),
        change_plan_status=FullTaskStageStatus(
            stage="change-plan",
            status="success",
            report_path="outputs/reports/change-plan.md",
            json_path="outputs/json/change-plan.json",
        ),
        patch_status=FullTaskStageStatus(
            stage="patch",
            status="dry_run",
            report_path="outputs/reports/patch.md",
            json_path="outputs/json/patch.json",
        ),
        test_status=FullTaskStageStatus(
            stage="test",
            status="failed",
            report_path="outputs/reports/test.md",
            json_path="outputs/json/test.json",
            errors=["Test verification failed."],
        ),
        repair_status=FullTaskStageStatus(stage="repair-loop", status="skipped"),
        git_status=FullTaskStageStatus(stage="git-workflow", status="blocked"),
        final_report_status=FullTaskStageStatus(stage="final-report", status="pending"),
        archive_status=FullTaskStageStatus(stage="archive", status="success"),
        generated_reports=["outputs/reports/analysis.md", "outputs/reports/test.md"],
        generated_json_files=["outputs/json/analysis.json", "outputs/json/test.json"],
        warnings=["Need manual review."],
        errors=["Git stage blocked."],
    )

    paths = service.build(result=result)

    assert paths.markdown_path.exists()
    payload = paths.json_path.read_text(encoding="utf-8")
    markdown = paths.markdown_path.read_text(encoding="utf-8")
    assert "overall_status" in payload
    assert "AutoCodingEngineer Final Task Report" in markdown
    assert "## 4. ChangePlan Summary" in markdown
    assert "## 8. Git Summary" in markdown
    assert "## 10. TaskRun Archive Summary" in markdown
