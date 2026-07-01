from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace

from typer.testing import CliRunner

import app.cli as cli_module
from app.cli import app


def test_cli_mode_change_plan_invokes_pipeline(monkeypatch, tmp_path: Path) -> None:
    captured: dict[str, object] = {}

    class FakePipeline:
        def run(self, **kwargs):
            captured.update(kwargs)
            return SimpleNamespace(
                plan=SimpleNamespace(plan_id="plan-demo"),
                validation=SimpleNamespace(blocked=False, manual_review_required=True),
                report_path=str(tmp_path / "outputs" / "reports" / "change-plan.md"),
                json_path=str(tmp_path / "outputs" / "json" / "change-plan.json"),
            )

    monkeypatch.setattr(cli_module, "ChangePlanningPipeline", FakePipeline)

    result = CliRunner().invoke(
        app,
        [
            "--repo",
            str(tmp_path),
            "--mode",
            "change-plan",
            "--task",
            "Fix upload regression",
            "--change-plan-max-files",
            "2",
            "--change-plan-manual-review",
        ],
    )

    assert result.exit_code == 0
    assert captured["change_plan_max_files"] == 2
    assert captured["change_plan_manual_review"] is True
    assert "Change planning completed." in result.stdout
