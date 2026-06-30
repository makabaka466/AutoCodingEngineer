from pathlib import Path

from typer.testing import CliRunner

from app.cli import app


def test_cli_analyze_accepts_no_llm_flag(sample_repo_path: Path):
    result = CliRunner().invoke(
        app,
        [
            "--project-path",
            str(sample_repo_path),
            "--task",
            "优化上传接口事务一致性问题",
            "--mode",
            "analyze",
            "--no-llm",
        ],
    )

    assert result.exit_code == 0
