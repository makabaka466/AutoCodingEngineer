from __future__ import annotations

import json
from pathlib import Path
from types import SimpleNamespace

from typer.testing import CliRunner

import app.cli as cli_module
from app.cli import app


def test_cli_mode_patch_defaults_to_dry_run(monkeypatch, tmp_path: Path) -> None:
    captured: dict[str, object] = {}

    class FakePipeline:
        def run(self, **kwargs):
            captured.update(kwargs)
            return SimpleNamespace(
                status="dry_run",
                report_path=str(tmp_path / "outputs" / "reports" / "patch.md"),
                json_path=str(tmp_path / "outputs" / "json" / "patch.json"),
            )

    monkeypatch.setattr(cli_module, "ProtectedPatchPipeline", FakePipeline)
    patch_file = tmp_path / "demo.patch"
    patch_file.write_text("demo", encoding="utf-8")

    result = CliRunner().invoke(
        app,
        [
            "--repo",
            str(tmp_path),
            "--mode",
            "patch",
            "--patch-file",
            str(patch_file),
            "--task",
            "Fix demo bug",
        ],
    )

    assert result.exit_code == 0
    assert captured["patch_dry_run"] is True
    assert "Protected patch pipeline completed." in result.stdout


def test_cli_mode_patch_apply_without_yes_stays_non_writing(monkeypatch, tmp_path: Path) -> None:
    captured: dict[str, object] = {}

    class FakePipeline:
        def run(self, **kwargs):
            captured.update(kwargs)
            return SimpleNamespace(
                status="blocked",
                report_path=str(tmp_path / "outputs" / "reports" / "patch.md"),
                json_path=str(tmp_path / "outputs" / "json" / "patch.json"),
            )

    monkeypatch.setattr(cli_module, "ProtectedPatchPipeline", FakePipeline)
    patch_file = tmp_path / "demo.patch"
    patch_file.write_text("demo", encoding="utf-8")

    result = CliRunner().invoke(
        app,
        [
            "--repo",
            str(tmp_path),
            "--mode",
            "patch",
            "--patch-file",
            str(patch_file),
            "--patch-apply",
            "--task",
            "Fix demo bug",
        ],
    )

    assert result.exit_code == 0
    assert captured["patch_dry_run"] is True


def test_cli_mode_patch_passes_change_plan_file(monkeypatch, tmp_path: Path) -> None:
    captured: dict[str, object] = {}

    class FakePipeline:
        def run(self, **kwargs):
            captured.update(kwargs)
            return SimpleNamespace(
                status="success",
                report_path=str(tmp_path / "outputs" / "reports" / "patch.md"),
                json_path=str(tmp_path / "outputs" / "json" / "patch.json"),
            )

    monkeypatch.setattr(cli_module, "ProtectedPatchPipeline", FakePipeline)
    patch_file = tmp_path / "demo.patch"
    patch_file.write_text("demo", encoding="utf-8")
    change_plan_file = tmp_path / "plan.json"
    change_plan_file.write_text(json.dumps({"task_id": "x"}), encoding="utf-8")

    result = CliRunner().invoke(
        app,
        [
            "--repo",
            str(tmp_path),
            "--mode",
            "patch",
            "--patch-file",
            str(patch_file),
            "--change-plan-file",
            str(change_plan_file),
            "--patch-apply",
            "--patch-yes",
            "--task",
            "Fix demo bug",
        ],
    )

    assert result.exit_code == 0
    assert captured["change_plan_file"] == change_plan_file
