import json
from pathlib import Path

from typer.testing import CliRunner

from app.cli import app


def test_cli_mode_repair_loop_runs_from_existing_reports(sample_repo_path: Path, tmp_path: Path):
    test_report = tmp_path / "test-report.json"
    change_report = tmp_path / "change-report.json"
    test_report.write_text(
        json.dumps(
            {
                "project_path": str(sample_repo_path),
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
                "task": {"description": "repair lint issue", "project_path": str(sample_repo_path)},
                "changed_files": ["src/upload_service.py"],
                "diff_summary": "@@ sample diff @@",
            }
        ),
        encoding="utf-8",
    )

    result = CliRunner().invoke(
        app,
        [
            "--project-path",
            str(sample_repo_path),
            "--mode",
            "repair-loop",
            "--test-report",
            str(test_report),
            "--change-report",
            str(change_report),
            "--repair-dry-run",
        ],
    )

    assert result.exit_code == 0
    assert "repair loop" in result.stdout.lower()
