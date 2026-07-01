from pathlib import Path

from app.core.models.full_task_models import FullTaskResult, FullTaskStageStatus
from app.modules.task_run_recorder.service import TaskRunRecorderService


class _FakeGitTool:
    def is_git_repo(self, _project_path: Path) -> bool:
        return True

    def get_current_branch(self, _project_path: Path) -> str:
        return "codex/test"

    def get_head_sha(self, _project_path: Path) -> str:
        return "abc123"


def _result(tmp_path: Path) -> FullTaskResult:
    return FullTaskResult(
        task_id="task-demo",
        repo_path=str(tmp_path),
        task_description="Fix upload regression",
        overall_status="partial_success",
        analysis_status=FullTaskStageStatus(stage="analysis", status="success"),
        change_plan_status=FullTaskStageStatus(stage="change-plan", status="success"),
        patch_status=FullTaskStageStatus(stage="patch", status="blocked", errors=["need yes"]),
        test_status=FullTaskStageStatus(stage="test", status="failed", errors=["tests failed"]),
        repair_status=FullTaskStageStatus(
            stage="repair-loop",
            status="skipped",
            warnings=["Repair loop not enabled."],
        ),
        git_status=FullTaskStageStatus(stage="git-workflow", status="blocked", errors=["git yes"]),
        final_report_status=FullTaskStageStatus(stage="final-report", status="success"),
        archive_status=FullTaskStageStatus(stage="archive", status="pending"),
        warnings=["task warning"],
        errors=["task error"],
    )


def test_task_run_recorder_builds_task_run_and_manual_review_items(tmp_path: Path) -> None:
    recorder = TaskRunRecorderService(git_tool=_FakeGitTool())
    task_run = recorder.record(
        _result(tmp_path),
        full_result_payload={
            "change_plan_summary": {
                "manual_review_required": True,
                "manual_review_reasons": ["Touches orchestration"],
                "allowed_files": ["app/pipelines/full_task_pipeline.py"],
                "protected_files": [],
                "global_risk_level": "high",
            }
        },
    )

    assert task_run.branch_name == "codex/test"
    assert task_run.commit_hash_after == "abc123"
    assert len(task_run.stages) == 8
    assert task_run.manual_review_items[0].severity == "high"


def test_task_run_recorder_tolerates_missing_payload_fields(tmp_path: Path) -> None:
    recorder = TaskRunRecorderService(git_tool=_FakeGitTool())
    task_run = recorder.record(_result(tmp_path), full_result_payload={})

    assert task_run.run_id
    assert any("change_plan_summary" in item for item in task_run.warnings)
