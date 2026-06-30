import json
from pathlib import Path

from app.core.models.repair_models import (
    FailureAnalysis,
    RepairAction,
    RepairLoopResult,
    RepairPlan,
    RepairRoundResult,
)
from app.modules.repair_report_builder.service import RepairReportBuilderService


def test_repair_report_builder_writes_markdown_and_json(tmp_path: Path):
    service = RepairReportBuilderService(output_root=tmp_path / "outputs")
    analysis = FailureAnalysis(
        summary="lint failure in changed file",
        failure_categories=["lint_failed"],
        can_auto_repair=True,
        related_files=["app/demo.py"],
    )
    plan = RepairPlan(
        round_no=1,
        goal="repair lint failure",
        failure_analysis=analysis,
        actions=[
            RepairAction(
                action_type="patch",
                target_file="app/demo.py",
                reason="low risk",
                requires_human_confirmation=False,
            )
        ],
        candidate_files=["app/demo.py"],
        should_apply_patch=True,
    )
    result = RepairLoopResult(
        task_description="repair demo",
        project_path=str(tmp_path),
        max_rounds=1,
        total_rounds=1,
        final_status="manual_required",
        final_summary="repair blocked in dry-run",
        repair_applied=False,
        tests_finally_passed=False,
        rounds=[
            RepairRoundResult(
                round_no=1,
                failure_analysis=analysis,
                repair_plan=plan,
                patch_applied=False,
                diff_guard_passed=False,
                diff_guard_errors=["guard failed"],
                tests_passed=False,
                stopped_reason="dry-run only",
            )
        ],
    )

    report = service.build(result)

    assert Path(report.markdown_path).exists()
    assert Path(report.json_path).exists()

    markdown_text = Path(report.markdown_path).read_text(encoding="utf-8")
    payload = json.loads(Path(report.json_path).read_text(encoding="utf-8"))

    assert "# Repair Loop Report" in markdown_text
    assert "repair blocked in dry-run" in markdown_text
    assert "Diff Guard" in markdown_text
    assert payload["final_status"] == "manual_required"
    assert payload["rounds"][0]["repair_plan"]["goal"] == "repair lint failure"
