from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace

from typer.testing import CliRunner

import app.cli as cli_module
from app.cli import app


def test_cli_mode_full_runs_pipeline_and_passes_flags(monkeypatch, tmp_path: Path) -> None:
    captured: dict[str, object] = {}

    class FakePipeline:
        def run(self, **kwargs):
            captured.update(kwargs)
            return SimpleNamespace(
                overall_status="success",
                final_report_path=str(tmp_path / "outputs" / "reports" / "final.md"),
                final_json_path=str(tmp_path / "outputs" / "json" / "final.json"),
                archive_report_path=str(tmp_path / "outputs" / "reports" / "archive.md"),
                archive_json_path=str(tmp_path / "outputs" / "json" / "archive.json"),
            )

    monkeypatch.setattr(cli_module, "FullTaskPipeline", FakePipeline)

    result = CliRunner().invoke(
        app,
        [
            "--project-path",
            str(tmp_path),
            "--mode",
            "full",
            "--task",
            "Fix tracked file regression",
            "--repair-on-fail",
            "--repair-dry-run",
            "--git-create-branch",
            "--git-commit",
            "--git-yes",
        ],
    )

    assert result.exit_code == 0
    assert captured["repair_on_fail"] is True
    assert captured["git_create_branch"] is True
    assert captured["git_commit"] is True
    assert captured["full_disable_archive"] is False
    assert "Full task pipeline completed." in result.stdout
