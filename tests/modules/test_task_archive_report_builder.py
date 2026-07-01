import json
from pathlib import Path

from app.core.models.task_run_models import TaskArtifact, TaskRun, TaskRunStage
from app.modules.task_archive_report_builder.service import TaskArchiveReportBuilderService


def test_task_archive_report_builder_writes_markdown_and_json(tmp_path: Path) -> None:
    task_run = TaskRun(
        run_id="run-demo",
        task_id="task-demo",
        task_description="Fix upload regression",
        repo_path=str(tmp_path),
        started_at="2026-07-01T10:00:00",
        overall_status="success",
        stages=[TaskRunStage(name="analysis", status="success", summary="ok")],
        artifacts=[
            TaskArtifact(
                artifact_id="artifact-001",
                kind="analysis_report",
                path="outputs/reports/analysis.md",
                related_stage="analysis",
                format="md",
                exists=True,
            )
        ],
    )

    result = TaskArchiveReportBuilderService(output_root=tmp_path / "outputs").build(
        task_run=task_run,
        artifact_index_path="outputs/json/artifact-index-demo.json",
    )

    assert Path(result.report_path).exists()
    payload = json.loads(Path(result.json_path).read_text(encoding="utf-8"))
    markdown = Path(result.report_path).read_text(encoding="utf-8")
    assert payload["task_run"]["run_id"] == "run-demo"
    assert "AutoCodingEngineer Task Run Archive" in markdown
