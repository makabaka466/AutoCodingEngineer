import json
from pathlib import Path

from app.core.models.full_task_models import FullTaskResult, FullTaskStageStatus
from app.modules.artifact_index_builder.service import ArtifactIndexBuilderService


def test_artifact_index_builder_collects_present_and_missing_artifacts(tmp_path: Path) -> None:
    outputs = tmp_path / "outputs"
    report = outputs / "reports" / "analysis.md"
    report.parent.mkdir(parents=True, exist_ok=True)
    report.write_text("analysis", encoding="utf-8")
    result = FullTaskResult(
        task_id="task-demo",
        repo_path=str(tmp_path),
        task_description="Fix upload regression",
        analysis_status=FullTaskStageStatus(
            stage="analysis",
            status="success",
            report_path=str(report),
            json_path=str(outputs / "json" / "analysis.json"),
        ),
        change_plan_status=FullTaskStageStatus(stage="change-plan", status="success"),
        patch_status=FullTaskStageStatus(stage="patch", status="skipped"),
        test_status=FullTaskStageStatus(stage="test", status="skipped"),
        repair_status=FullTaskStageStatus(stage="repair-loop", status="skipped"),
        git_status=FullTaskStageStatus(stage="git-workflow", status="skipped"),
        final_report_status=FullTaskStageStatus(stage="final-report", status="skipped"),
        archive_status=FullTaskStageStatus(stage="archive", status="pending"),
    )

    index = ArtifactIndexBuilderService(output_root=outputs).build(
        result,
        include_missing_artifacts=True,
    )

    assert Path(index.json_path).exists()
    payload = json.loads(Path(index.json_path).read_text(encoding="utf-8"))
    assert payload["artifacts"]
    assert any(item.kind == "analysis_report" and item.exists for item in index.artifacts)
    assert any(not item.exists for item in index.artifacts)
