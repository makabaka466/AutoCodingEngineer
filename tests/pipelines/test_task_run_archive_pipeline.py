from __future__ import annotations

import json
from pathlib import Path

from app.core.models.full_task_models import FullTaskResult, FullTaskStageStatus
from app.pipelines.task_run_archive_pipeline import TaskRunArchivePipeline


def test_task_run_archive_pipeline_generates_archive_outputs(tmp_path: Path) -> None:
    outputs = tmp_path / "outputs"
    final_json = outputs / "json" / "final-task-report-demo.json"
    final_json.parent.mkdir(parents=True, exist_ok=True)
    final_report = outputs / "reports" / "final-task-report-demo.md"
    final_report.parent.mkdir(parents=True, exist_ok=True)
    final_report.write_text("final", encoding="utf-8")
    result = FullTaskResult(
        task_id="task-demo",
        repo_path=str(tmp_path),
        task_description="Fix upload regression",
        overall_status="success",
        analysis_status=FullTaskStageStatus(stage="analysis", status="success"),
        change_plan_status=FullTaskStageStatus(stage="change-plan", status="success"),
        patch_status=FullTaskStageStatus(stage="patch", status="skipped"),
        test_status=FullTaskStageStatus(stage="test", status="success"),
        repair_status=FullTaskStageStatus(stage="repair-loop", status="skipped"),
        git_status=FullTaskStageStatus(stage="git-workflow", status="skipped"),
        final_report_status=FullTaskStageStatus(stage="final-report", status="success"),
        archive_status=FullTaskStageStatus(stage="archive", status="pending"),
        final_report_path=str(final_report),
        final_json_path=str(final_json),
    )
    final_json.write_text(
        json.dumps(
            {
                "result": result.model_dump(mode="json"),
                "analysis_summary": {},
                "change_plan_summary": {},
                "patch_summary": {},
                "test_summary": {},
                "repair_summary": {},
                "git_summary": {},
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )

    archive = TaskRunArchivePipeline().run(
        full_result=result,
        full_result_json=final_json,
    )

    assert Path(archive.report_path).exists()
    assert Path(archive.json_path).exists()
    assert Path(archive.artifact_index_path).exists()
