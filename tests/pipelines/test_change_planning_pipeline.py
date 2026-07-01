from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace

from app.core.models.change_plan_models import ChangePlan, ChangePlanValidationResult, ChangeTarget
from app.pipelines.change_planning_pipeline import ChangePlanningPipeline


def _analysis_result(tmp_path: Path):
    return SimpleNamespace(
        task=SimpleNamespace(description="Fix upload regression", project_path=tmp_path),
        analysis=SimpleNamespace(
            task_type="bug_fix",
            task_type_reason="Touches upload path",
            task_summary="Fix upload regression safely",
            risk_level="medium",
            risk_reasons=["Touches pipeline flow"],
            uncertainties=[],
            related_files=[
                SimpleNamespace(
                    path="app/pipelines/full_task_pipeline.py",
                    reason="Entry point for task orchestration",
                    score=0.9,
                    matched_lines=[],
                )
            ],
        ),
        scope_control=SimpleNamespace(
            protected_logic=["Keep external CLI stable"],
            forbidden_changes=[],
            test_suggestions=["Run full pytest"],
            regression_test_suggestions=["Run orchestration tests"],
        ),
    )


def test_change_planning_pipeline_builds_report_and_normalizes_plan(tmp_path: Path) -> None:
    pipeline = ChangePlanningPipeline()
    pipeline.analysis_pipeline = SimpleNamespace(run=lambda **_: _analysis_result(tmp_path))

    result = pipeline.run(
        project_path=tmp_path,
        task_description="Fix upload regression",
        change_plan_allowed_files=["app/pipelines/full_task_pipeline.py"],
        change_plan_manual_review=True,
        change_plan_test_commands=["python -m pytest tests/pipelines -v"],
    )

    assert result.plan.plan_id
    assert result.validation.manual_review_required is True
    assert result.plan.test_commands == ["python -m pytest tests/pipelines -v"]
    assert Path(result.report_path).exists()
    assert Path(result.json_path).exists()


def test_change_planning_pipeline_accepts_saved_analysis_json(tmp_path: Path) -> None:
    pipeline = ChangePlanningPipeline()
    fake_plan = ChangePlan(
        task_id="change-plan-demo",
        task_description="Fix regression",
        repo_path=str(tmp_path),
        summary="demo",
        allowed_files=["app/demo.py"],
        protected_files=[],
        targets=[
            ChangeTarget(
                path="app/demo.py",
                reason="demo",
                allowed_operations=["read", "update"],
            )
        ],
    )
    pipeline.change_plan_builder = SimpleNamespace(build=lambda *_, **__: fake_plan)
    pipeline.change_plan_enricher = SimpleNamespace(
        enrich=lambda plan, *_: plan.model_copy(update={"plan_id": "plan-demo"})
    )
    pipeline.change_plan_validator = SimpleNamespace(
        validate=lambda plan: ChangePlanValidationResult(
            valid=True,
            normalized_allowed_files=plan.allowed_files,
            normalized_protected_files=plan.protected_files,
            effective_targets=plan.targets,
        )
    )

    analysis_json = tmp_path / "analysis.json"
    analysis_json.write_text("{}", encoding="utf-8")

    from app.pipelines import change_planning_pipeline as pipeline_module

    original_loader = pipeline_module.load_analysis_pipeline_result
    pipeline_module.load_analysis_pipeline_result = lambda _: _analysis_result(tmp_path)
    try:
        result = pipeline.run(
            project_path=tmp_path,
            analysis_json=analysis_json,
        )
    finally:
        pipeline_module.load_analysis_pipeline_result = original_loader

    assert result.plan.plan_id == "plan-demo"
