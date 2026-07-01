from pathlib import Path

from app.core.models.full_task_models import FullTaskResult, FullTaskStageStatus
from app.core.models.task_run_models import TaskRun, TaskRunStage
from app.modules.execution_audit_builder.service import ExecutionAuditBuilderService


def test_execution_audit_builder_generates_decisions_confirmations_risks_and_actions(
    tmp_path: Path,
) -> None:
    task_run = TaskRun(
        run_id="run-demo",
        task_id="task-demo",
        task_description="Fix upload regression",
        repo_path=str(tmp_path),
        started_at="2026-07-01T10:00:00",
        overall_status="partial_success",
        stages=[],
    )
    result = FullTaskResult(
        task_id="task-demo",
        repo_path=str(tmp_path),
        task_description="Fix upload regression",
        overall_status="partial_success",
        analysis_status=FullTaskStageStatus(stage="analysis", status="success"),
        change_plan_status=FullTaskStageStatus(stage="change-plan", status="success"),
        patch_status=FullTaskStageStatus(
            stage="patch",
            status="blocked",
            errors=["Real patch execution requires --patch-yes."],
        ),
        test_status=FullTaskStageStatus(stage="test", status="failed", errors=["tests failed"]),
        repair_status=FullTaskStageStatus(
            stage="repair-loop",
            status="skipped",
            warnings=["Repair loop not enabled."],
        ),
        git_status=FullTaskStageStatus(
            stage="git-workflow",
            status="blocked",
            errors=["git stage requires --git-yes"],
        ),
        final_report_status=FullTaskStageStatus(stage="final-report", status="success"),
        archive_status=FullTaskStageStatus(stage="archive", status="pending"),
    )
    task_run.stages = [
        TaskRunStage(
            name="patch",
            status="blocked",
            summary="blocked",
            errors=["Real patch execution requires --patch-yes."],
        ),
        TaskRunStage(
            name="test",
            status="failed",
            summary="failed",
            errors=["tests failed"],
        ),
        TaskRunStage(
            name="repair-loop",
            status="skipped",
            summary="skipped",
            warnings=["Repair loop not enabled."],
        ),
    ]

    audited = ExecutionAuditBuilderService().build(
        task_run,
        result,
        full_result_payload={
            "analysis_summary": {
                "risk_reasons": ["High-risk analysis result requires manual review."],
                "related_files": ["app/pipelines/full_task_pipeline.py"],
            },
            "change_plan_summary": {
                "manual_review_required": True,
                "manual_review_reasons": ["Touches orchestration"],
                "allowed_files": ["app/pipelines/full_task_pipeline.py"],
                "global_risk_level": "high",
            },
            "test_summary": {
                "log_index_path": "outputs/test-logs/index.json",
            },
        },
    )

    assert audited.confirmations
    assert audited.risk_audits
    assert audited.manual_review_items
    assert any("--repair-on-fail" in item for item in audited.next_actions)
