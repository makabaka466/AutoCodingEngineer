import json
from pathlib import Path

from app.pipelines.repair_loop_pipeline import RepairLoopPipeline


def test_repair_loop_apply_requires_explicit_repair_apply_and_repair_yes(tmp_path: Path):
    project_path = tmp_path / "repo"
    project_path.mkdir()
    (project_path / "pyproject.toml").write_text("[project]\nname='demo'\n", encoding="utf-8")
    (project_path / "demo.py").write_text("value = 1\n", encoding="utf-8")

    test_report = tmp_path / "test-report.json"
    change_report = tmp_path / "change-report.json"
    test_report.write_text(
        json.dumps(
            {
                "project_path": str(project_path),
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
                "task": {"description": "repair lint issue", "project_path": str(project_path)},
                "changed_files": ["demo.py"],
                "diff_summary": "@@ sample diff @@",
            }
        ),
        encoding="utf-8",
    )

    result = RepairLoopPipeline().run(
        project_path=project_path,
        test_report_path=test_report,
        change_report_path=change_report,
        max_rounds=1,
        repair_dry_run=False,
        repair_apply=False,
        repair_yes=False,
    )

    assert result.final_status == "manual_required"
    assert result.repair_applied is False
    assert result.rounds[0].patch_applied is False


def test_repair_loop_allowed_path_runs_patch_apply_guard_and_tests(tmp_path: Path):
    project_path = tmp_path / "repo"
    project_path.mkdir()
    (project_path / "pyproject.toml").write_text(
        "[project]\nname='demo'\n[project.optional-dependencies]\ndev=['pytest']\n",
        encoding="utf-8",
    )
    (project_path / "demo.py").write_text("value = 1\n", encoding="utf-8")
    (project_path / "tests").mkdir()
    (project_path / "tests" / "test_demo.py").write_text(
        "from demo import value\n\n\ndef test_demo():\n    assert value == 1\n",
        encoding="utf-8",
    )

    test_report = tmp_path / "test-report.json"
    change_report = tmp_path / "change-report.json"
    test_report.write_text(
        json.dumps(
            {
                "project_path": str(project_path),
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
                "task": {"description": "repair lint issue", "project_path": str(project_path)},
                "changed_files": ["demo.py"],
                "diff_summary": "@@ sample diff @@",
            }
        ),
        encoding="utf-8",
    )

    result = RepairLoopPipeline().run(
        project_path=project_path,
        test_report_path=test_report,
        change_report_path=change_report,
        max_rounds=1,
        repair_dry_run=False,
        repair_apply=True,
        repair_yes=True,
    )

    assert result.repair_applied is True
    assert result.rounds[0].patch_applied is True
    assert result.rounds[0].diff_guard_passed is True
    assert result.rounds[0].test_report_path is not None
    assert result.tests_finally_passed is True
