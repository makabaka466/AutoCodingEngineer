from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace

from app.pipelines.protected_patch_pipeline import ProtectedPatchPipeline


def test_protected_patch_pipeline_builds_plan_and_runs_dry_run(tmp_path: Path) -> None:
    pipeline = ProtectedPatchPipeline()
    pipeline.analysis_pipeline = SimpleNamespace(
        run=lambda **_: SimpleNamespace(
            task=SimpleNamespace(description="Fix demo bug", project_path=tmp_path),
            analysis=SimpleNamespace(
                task_summary="demo",
                related_files=[SimpleNamespace(path="src/demo.py", reason="match")],
                risk_level="low",
                risk_reasons=[],
                uncertainties=[],
            ),
            scope_control=SimpleNamespace(
                protected_logic=[],
                forbidden_changes=[],
                test_suggestions=["pytest"],
                regression_test_suggestions=[],
            ),
        )
    )
    pipeline.executor = SimpleNamespace(
        execute=lambda request: SimpleNamespace(
            status="dry_run",
            dry_run=True,
            applied=False,
            changed_files=["src/demo.py"],
            blocked_files=[],
            backups=[],
            diff_summary="+ new",
            diff_lines=1,
            validation_warnings=[],
            validation_errors=[],
            rollback_performed=False,
            rollback_errors=[],
            model_dump=lambda mode="json": {
                "status": "dry_run",
                "dry_run": True,
                "applied": False,
                "changed_files": ["src/demo.py"],
                "blocked_files": [],
                "backups": [],
                "diff_summary": "+ new",
                "diff_lines": 1,
                "validation_warnings": [],
                "validation_errors": [],
                "rollback_performed": False,
                "rollback_errors": [],
                "report_path": None,
                "json_path": None,
            },
        )
    )

    result = pipeline.run(
        project_path=tmp_path,
        task_description="Fix demo bug",
        patch_content="diff --git a/src/demo.py b/src/demo.py\n+++ b/src/demo.py\n-old\n+new\n",
    )

    assert result.status == "dry_run"
    assert result.change_plan is not None
    assert Path(result.change_plan_path).exists()
