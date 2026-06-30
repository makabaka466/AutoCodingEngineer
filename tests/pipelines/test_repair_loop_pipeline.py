import json
import shutil
from pathlib import Path

from app.pipelines.repair_loop_pipeline import RepairLoopPipeline


def test_repair_loop_pipeline_dry_run_does_not_modify_files(sample_repo_path, tmp_path: Path):
    project_copy = tmp_path / "repo"
    shutil.copytree(sample_repo_path, project_copy)
    target_file = project_copy / "src" / "upload_service.py"
    before_text = target_file.read_text(encoding="utf-8")

    test_report = tmp_path / "test-report.json"
    change_report = tmp_path / "change-report.json"
    test_report.write_text(
        json.dumps(
            {
                "project_path": str(project_copy),
                "test_run_result": {
                    "passed": False,
                    "results": [
                        {
                            "name": "ruff",
                            "command": ["python", "-m", "ruff", "check", "."],
                            "passed": False,
                            "stdout_preview": "",
                            "stderr_preview": "F401 imported but unused",
                            "failure_category": "lint_failed",
                            "log_index_path": str(tmp_path / "index.json"),
                        }
                    ],
                },
            }
        ),
        encoding="utf-8",
    )
    change_report.write_text(
        json.dumps(
            {
                "task": {
                    "description": "repair lint issue",
                    "project_path": str(project_copy),
                },
                "changed_files": ["src/upload_service.py"],
                "diff_summary": "@@ sample diff @@",
            }
        ),
        encoding="utf-8",
    )

    result = RepairLoopPipeline().run(
        project_path=project_copy,
        test_report_path=test_report,
        change_report_path=change_report,
        max_rounds=1,
        repair_dry_run=True,
    )

    assert result.final_status == "manual_required"
    assert result.rounds[0].patch_applied is False
    assert target_file.read_text(encoding="utf-8") == before_text


def test_repair_loop_pipeline_generates_report_for_blocked_failure(
    sample_repo_path,
    tmp_path: Path,
):
    test_report = tmp_path / "test-report.json"
    test_report.write_text(
        json.dumps(
            {
                "project_path": str(sample_repo_path),
                "test_run_result": {
                    "passed": False,
                    "results": [
                        {
                            "name": "pytest",
                            "command": ["python", "-m", "pytest", "-v"],
                            "passed": False,
                            "stdout_preview": "",
                            "stderr_preview": "Command timed out",
                            "failure_category": "timeout",
                        }
                    ],
                },
            }
        ),
        encoding="utf-8",
    )

    result = RepairLoopPipeline().run(
        project_path=sample_repo_path,
        test_report_path=test_report,
        max_rounds=1,
        repair_dry_run=True,
    )

    assert result.final_status == "blocked"
    assert Path(result.report_markdown_path).exists()
    assert Path(result.report_json_path).exists()
