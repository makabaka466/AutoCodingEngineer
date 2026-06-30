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
            "Optimize upload workflow consistency",
        ],
    )

    assert result.exit_code == 0
    assert "Analysis complete" in result.stdout


def test_cli_accepts_optional_analysis_tuning(sample_repo_path: Path, tmp_path: Path):
    runner = CliRunner()

    result = runner.invoke(
        app,
        [
            "--project-path",
            str(sample_repo_path),
            "--task",
            "Optimize upload workflow consistency",
            "--top-k",
            "5",
            "--context-lines",
            "2",
            "--output-dir",
            str(tmp_path / "outputs"),
            "--no-snippets",
        ],
    )

    assert result.exit_code == 0
    assert "Analysis complete" in result.stdout
