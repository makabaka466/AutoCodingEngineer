import json
from pathlib import Path

from typer.testing import CliRunner

from app.cli import app


def test_cli_supports_backward_compatible_invocation(sample_repo_path: Path):
    runner = CliRunner()

    result = runner.invoke(
        app,
        [
            "--project-path",
            str(sample_repo_path),
            "--task",
            "优化上传接口事务一致性问题",
        ],
    )

    assert result.exit_code == 0
    assert "Analysis completed." in result.stdout


def test_cli_plan_change_dry_run(sample_repo_path: Path):
    runner = CliRunner()

    result = runner.invoke(
        app,
        [
            "--project-path",
            str(sample_repo_path),
            "--task",
            "修复上传接口中 IOT 表成功但 testMod 表缺失的问题",
            "--mode",
            "plan-change",
            "--dry-run",
        ],
    )

    assert result.exit_code == 0
    assert "Change plan generated." in result.stdout


def test_cli_apply_change_requires_apply_flag(sample_repo_path: Path):
    runner = CliRunner()

    result = runner.invoke(
        app,
        [
            "--project-path",
            str(sample_repo_path),
            "--task",
            "修复上传接口中 IOT 表成功但 testMod 表缺失的问题",
            "--mode",
            "apply-change",
        ],
    )

    assert result.exit_code != 0
    assert "apply-change requires an explicit --apply flag" in result.stdout


def test_cli_plan_change_supports_analysis_json(
    tmp_path: Path,
    sample_task,
    sample_summary,
    sample_analysis,
    sample_scope,
):
    analysis_json = tmp_path / "analysis.json"
    analysis_json.write_text(
        json.dumps(
            {
                "task": sample_task.model_dump(mode="json"),
                "project_summary": sample_summary.model_dump(mode="json"),
                "analysis": sample_analysis.model_dump(mode="json"),
                "scope_control": sample_scope.model_dump(mode="json"),
                "report_paths": {
                    "json_path": "outputs/json/demo.json",
                    "markdown_path": "outputs/reports/demo.md",
                },
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )

    runner = CliRunner()
    result = runner.invoke(
        app,
        [
            "--project-path",
            str(sample_task.project_path),
            "--analysis-json",
            str(analysis_json),
            "--mode",
            "plan-change",
            "--dry-run",
        ],
    )

    assert result.exit_code == 0
    assert "Change plan generated." in result.stdout
