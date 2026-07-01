from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace

from typer.testing import CliRunner

import app.cli as cli_module
from app.cli import app


def test_cli_mode_archive_reads_full_result_json(monkeypatch, tmp_path: Path) -> None:
    captured: dict[str, object] = {}

    class FakePipeline:
        def run(self, **kwargs):
            captured.update(kwargs)
            return SimpleNamespace(
                report_path=str(tmp_path / "outputs" / "reports" / "archive.md"),
                json_path=str(tmp_path / "outputs" / "json" / "archive.json"),
                artifact_index_path=str(tmp_path / "outputs" / "json" / "artifact-index.json"),
            )

    monkeypatch.setattr(cli_module, "TaskRunArchivePipeline", FakePipeline)
    full_result_json = tmp_path / "final-task-report.json"
    full_result_json.write_text("{}", encoding="utf-8")

    result = CliRunner().invoke(
        app,
        [
            "--repo",
            str(tmp_path),
            "--mode",
            "archive",
            "--full-result-json",
            str(full_result_json),
        ],
    )

    assert result.exit_code == 0
    assert captured["full_result_json"] == full_result_json
    assert "Task run archive completed." in result.stdout
