import json
from pathlib import Path

from typer.testing import CliRunner

from app.cli import app


def test_cli_apply_change_with_yes_flag(sample_repo_path: Path):
    runner = CliRunner()

    result = runner.invoke(
        app,
        [
            "--project-path",
            str(sample_repo_path),
            "--task",
            "给上传接口增加日志",
            "--mode",
            "apply-change",
            "--apply",
            "--yes",
        ],
    )

    assert result.exit_code == 0


def test_cli_high_risk_protected_requires_confirm_token(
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
            "apply-change",
            "--apply",
            "--yes",
            "--allow-protected",
        ],
    )

    assert result.exit_code != 0
