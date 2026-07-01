from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace

from app.pipelines.full_task_pipeline import FullTaskPipeline


def _analysis_result(tmp_path: Path):
    return SimpleNamespace(
        analysis=SimpleNamespace(
            task_type="bug_fix",
            related_files=[SimpleNamespace(path="src/upload_service.py")],
            risk_level="low",
            risk_reasons=["touches upload flow"],
        ),
        scope_control=SimpleNamespace(protected_logic=["keep API shape"]),
        report_paths=SimpleNamespace(
            markdown_path=tmp_path / "outputs" / "reports" / "analysis.md",
            json_path=tmp_path / "outputs" / "json" / "analysis.json",
        ),
    )


def _test_result(tmp_path: Path, passed: bool):
    return SimpleNamespace(
        test_plan=SimpleNamespace(
            commands=[SimpleNamespace(command=["python", "-m", "pytest", "-v"])]
        ),
        test_run_result=SimpleNamespace(
            passed=passed,
            results=[
                SimpleNamespace(
                    command=["python", "-m", "pytest", "-v"],
                    failure_category=None if passed else "test_failed",
                    failure_summary=None if passed else "pytest failed",
                    log_index_path=str(tmp_path / "outputs" / "test-logs" / "index.json"),
                )
            ],
        ),
        report_markdown_path=str(tmp_path / "outputs" / "reports" / "test.md"),
        report_json_path=str(tmp_path / "outputs" / "json" / "test.json"),
    )


def _repair_result(tmp_path: Path, final_status: str):
    return SimpleNamespace(
        final_status=final_status,
        final_summary=f"repair {final_status}",
        total_rounds=1,
        repair_applied=False,
        tests_finally_passed=False,
        report_markdown_path=str(tmp_path / "outputs" / "reports" / "repair.md"),
        report_json_path=str(tmp_path / "outputs" / "json" / "repair.json"),
    )


def _git_result(tmp_path: Path, blocked: bool = False):
    return SimpleNamespace(
        status_check=SimpleNamespace(blocked=blocked, errors=["repo dirty"] if blocked else []),
        commit_plan=SimpleNamespace(
            blocked=blocked,
            blocked_reasons=["tests failed"] if blocked else [],
            message="fix: tracked-file-regression",
        ),
        branch_plan=SimpleNamespace(branch_name="fix/tracked-file-regression"),
        execution_summary=SimpleNamespace(
            branch_created=False,
            branch_name=None,
            commit_created=False,
        ),
        workflow_report_paths=SimpleNamespace(
            markdown_path=tmp_path / "outputs" / "reports" / "git.md",
            json_path=tmp_path / "outputs" / "json" / "git.json",
        ),
        pr_description_paths=SimpleNamespace(
            markdown_path=tmp_path / "outputs" / "reports" / "pr.md",
            json_path=tmp_path / "outputs" / "json" / "pr.json",
        ),
    )


def _patch_result(tmp_path: Path, status: str = "dry_run"):
    return SimpleNamespace(
        status=status,
        dry_run=True,
        applied=False,
        changed_files=["src/upload_service.py"],
        blocked_files=[] if status != "blocked" else ["src/upload_service.py"],
        diff_lines=1,
        validation_warnings=[],
        validation_errors=[] if status != "blocked" else ["blocked"],
        rollback_performed=False,
        report_path=str(tmp_path / "outputs" / "reports" / "patch.md"),
        json_path=str(tmp_path / "outputs" / "json" / "patch.json"),
        change_plan_path=str(tmp_path / "outputs" / "json" / "change-plan.json"),
    )


def _change_plan_result(tmp_path: Path, blocked: bool = False):
    return SimpleNamespace(
        plan=SimpleNamespace(plan_id="plan-demo"),
        validation=SimpleNamespace(
            valid=not blocked,
            blocked=blocked,
            errors=[] if not blocked else ["blocked"],
            warnings=[],
        ),
        report_path=str(tmp_path / "outputs" / "reports" / "change-plan.md"),
        json_path=str(tmp_path / "outputs" / "json" / "change-plan.json"),
    )


def _archive_result(tmp_path: Path):
    return SimpleNamespace(
        report_path=str(tmp_path / "outputs" / "reports" / "archive.md"),
        json_path=str(tmp_path / "outputs" / "json" / "archive.json"),
        artifact_index_path=str(tmp_path / "outputs" / "json" / "artifact-index.json"),
        warnings=[],
        errors=[],
        task_run=SimpleNamespace(artifacts=[], decisions=[], manual_review_items=[]),
    )


def test_full_task_pipeline_success_flow_generates_git_and_final_reports(tmp_path: Path) -> None:
    pipeline = FullTaskPipeline()
    pipeline.analysis_pipeline = SimpleNamespace(run=lambda **_: _analysis_result(tmp_path))
    pipeline.test_pipeline = SimpleNamespace(run=lambda **_: _test_result(tmp_path, passed=True))
    pipeline.git_workflow_pipeline = SimpleNamespace(
        run=lambda **_: _git_result(tmp_path, blocked=False)
    )

    result = pipeline.run(
        project_path=tmp_path,
        task_description="Fix tracked file regression",
    )

    assert result.analysis_status.status == "success"
    assert result.change_plan_status.status == "skipped"
    assert result.test_status.status == "success"
    assert result.repair_status.status == "skipped"
    assert result.git_status.status == "success"
    assert Path(result.final_report_path).exists()
    assert any(path.endswith("git.md") for path in result.generated_reports)


def test_full_task_pipeline_test_failure_without_repair_blocks_git(tmp_path: Path) -> None:
    pipeline = FullTaskPipeline()
    pipeline.analysis_pipeline = SimpleNamespace(run=lambda **_: _analysis_result(tmp_path))
    pipeline.test_pipeline = SimpleNamespace(run=lambda **_: _test_result(tmp_path, passed=False))

    result = pipeline.run(
        project_path=tmp_path,
        task_description="Fix tracked file regression",
    )

    assert result.test_status.status == "failed"
    assert result.repair_status.status == "skipped"
    assert result.git_status.status == "blocked"
    assert Path(result.final_report_path).exists()


def test_full_task_pipeline_runs_repair_when_enabled(tmp_path: Path) -> None:
    pipeline = FullTaskPipeline()
    pipeline.analysis_pipeline = SimpleNamespace(run=lambda **_: _analysis_result(tmp_path))
    pipeline.test_pipeline = SimpleNamespace(run=lambda **_: _test_result(tmp_path, passed=False))
    pipeline.repair_loop_pipeline = SimpleNamespace(
        run=lambda **_: _repair_result(tmp_path, final_status="manual_required")
    )

    result = pipeline.run(
        project_path=tmp_path,
        task_description="Fix tracked file regression",
        repair_on_fail=True,
        repair_dry_run=True,
    )

    assert result.repair_status.status == "success"
    assert result.repair_status.report_path


def test_full_task_pipeline_repair_failure_blocks_git_by_default(tmp_path: Path) -> None:
    pipeline = FullTaskPipeline()
    pipeline.analysis_pipeline = SimpleNamespace(run=lambda **_: _analysis_result(tmp_path))
    pipeline.test_pipeline = SimpleNamespace(run=lambda **_: _test_result(tmp_path, passed=False))
    pipeline.repair_loop_pipeline = SimpleNamespace(
        run=lambda **_: _repair_result(tmp_path, final_status="failed")
    )

    result = pipeline.run(
        project_path=tmp_path,
        task_description="Fix tracked file regression",
        repair_on_fail=True,
    )

    assert result.repair_status.status == "failed"
    assert result.git_status.status == "blocked"
    assert Path(result.final_report_path).exists()


def test_full_task_pipeline_can_enter_patch_stage_when_enabled(tmp_path: Path) -> None:
    patch_file = tmp_path / "demo.patch"
    patch_file.write_text("diff --git a/src/demo.py b/src/demo.py\n", encoding="utf-8")
    pipeline = FullTaskPipeline()
    pipeline.analysis_pipeline = SimpleNamespace(run=lambda **_: _analysis_result(tmp_path))
    pipeline.protected_patch_pipeline = SimpleNamespace(
        run=lambda **_: _patch_result(tmp_path, status="dry_run")
    )
    pipeline.test_pipeline = SimpleNamespace(run=lambda **_: _test_result(tmp_path, passed=True))
    pipeline.git_workflow_pipeline = SimpleNamespace(
        run=lambda **_: _git_result(tmp_path, blocked=False)
    )

    result = pipeline.run(
        project_path=tmp_path,
        task_description="Fix tracked file regression",
        full_enable_patch=True,
        full_patch_file=patch_file,
    )

    assert result.patch_status.status == "success"
    assert result.test_status.status == "success"


def test_full_task_pipeline_records_blocked_patch_stage(tmp_path: Path) -> None:
    patch_file = tmp_path / "demo.patch"
    patch_file.write_text("diff --git a/src/demo.py b/src/demo.py\n", encoding="utf-8")
    pipeline = FullTaskPipeline()
    pipeline.analysis_pipeline = SimpleNamespace(run=lambda **_: _analysis_result(tmp_path))
    pipeline.protected_patch_pipeline = SimpleNamespace(
        run=lambda **_: _patch_result(tmp_path, status="blocked")
    )
    pipeline.test_pipeline = SimpleNamespace(run=lambda **_: _test_result(tmp_path, passed=True))
    pipeline.git_workflow_pipeline = SimpleNamespace(
        run=lambda **_: _git_result(tmp_path, blocked=False)
    )

    result = pipeline.run(
        project_path=tmp_path,
        task_description="Fix tracked file regression",
        full_enable_patch=True,
        full_patch_file=patch_file,
    )

    assert result.patch_status.status == "blocked"
    assert Path(result.final_report_path).exists()


def test_full_task_pipeline_runs_change_plan_stage_when_enabled(tmp_path: Path) -> None:
    pipeline = FullTaskPipeline()
    pipeline.analysis_pipeline = SimpleNamespace(run=lambda **_: _analysis_result(tmp_path))
    pipeline.change_planning_pipeline = SimpleNamespace(
        run=lambda **_: _change_plan_result(tmp_path, blocked=False)
    )
    pipeline.test_pipeline = SimpleNamespace(run=lambda **_: _test_result(tmp_path, passed=True))
    pipeline.git_workflow_pipeline = SimpleNamespace(
        run=lambda **_: _git_result(tmp_path, blocked=False)
    )

    result = pipeline.run(
        project_path=tmp_path,
        task_description="Fix tracked file regression",
        full_enable_change_plan=True,
    )

    assert result.change_plan_status.status == "success"
    assert any(path.endswith("change-plan.md") for path in result.generated_reports)


def test_full_task_pipeline_runs_archive_stage_by_default(tmp_path: Path) -> None:
    pipeline = FullTaskPipeline()
    pipeline.analysis_pipeline = SimpleNamespace(run=lambda **_: _analysis_result(tmp_path))
    pipeline.test_pipeline = SimpleNamespace(run=lambda **_: _test_result(tmp_path, passed=True))
    pipeline.git_workflow_pipeline = SimpleNamespace(
        run=lambda **_: _git_result(tmp_path, blocked=False)
    )
    pipeline.task_run_archive_pipeline = SimpleNamespace(run=lambda **_: _archive_result(tmp_path))

    result = pipeline.run(
        project_path=tmp_path,
        task_description="Fix tracked file regression",
    )

    assert result.archive_status.status == "success"
    assert result.archive_report_path.endswith("archive.md")
    assert any(path.endswith("archive.md") for path in result.generated_reports)


def test_full_task_pipeline_can_disable_archive_stage(tmp_path: Path) -> None:
    pipeline = FullTaskPipeline()
    pipeline.analysis_pipeline = SimpleNamespace(run=lambda **_: _analysis_result(tmp_path))
    pipeline.test_pipeline = SimpleNamespace(run=lambda **_: _test_result(tmp_path, passed=True))
    pipeline.git_workflow_pipeline = SimpleNamespace(
        run=lambda **_: _git_result(tmp_path, blocked=False)
    )

    result = pipeline.run(
        project_path=tmp_path,
        task_description="Fix tracked file regression",
        full_disable_archive=True,
    )

    assert result.archive_status.status == "skipped"
    assert any("disabled" in item for item in result.archive_status.warnings)


def test_full_task_pipeline_records_archive_failure_as_warning_only(tmp_path: Path) -> None:
    pipeline = FullTaskPipeline()
    pipeline.analysis_pipeline = SimpleNamespace(run=lambda **_: _analysis_result(tmp_path))
    pipeline.test_pipeline = SimpleNamespace(run=lambda **_: _test_result(tmp_path, passed=True))
    pipeline.git_workflow_pipeline = SimpleNamespace(
        run=lambda **_: _git_result(tmp_path, blocked=False)
    )
    pipeline.task_run_archive_pipeline = SimpleNamespace(
        run=lambda **_: (_ for _ in ()).throw(RuntimeError("archive failed"))
    )

    result = pipeline.run(
        project_path=tmp_path,
        task_description="Fix tracked file regression",
    )

    assert result.archive_status.status == "failed"
    assert result.overall_status == "success"
    assert any("Archive stage failed" in item for item in result.warnings)
