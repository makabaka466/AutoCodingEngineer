from app.core.models.change_plan_models import ChangePlan
from app.modules.change_plan_enricher.service import ChangePlanEnricherService


def test_change_plan_enricher_generates_targets_and_intents(
    sample_task,
    sample_analysis,
    sample_scope,
):
    plan = ChangePlan(
        task_id="task-demo",
        task_description=sample_task.description,
        repo_path=str(sample_task.project_path),
        summary=sample_analysis.task_summary,
        allowed_files=["src/upload_service.py", "tests/test_demo.py"],
    )

    enriched = ChangePlanEnricherService().enrich(plan, sample_analysis, sample_scope)

    assert enriched.targets
    assert any(target.edit_intent == "fix_bug" for target in enriched.targets)
    assert any(target.test_suggestions for target in enriched.targets)
    assert enriched.global_risk_level in {"medium", "high"}


def test_change_plan_enricher_marks_manual_review_for_high_risk_targets(
    sample_task,
    sample_analysis,
    sample_scope,
):
    plan = ChangePlan(
        task_id="task-demo",
        task_description=sample_task.description,
        repo_path=str(sample_task.project_path),
        summary=sample_analysis.task_summary,
        allowed_files=["app/pipelines/demo.py"],
    )
    sample_analysis.risk_level = "high"

    enriched = ChangePlanEnricherService().enrich(plan, sample_analysis, sample_scope)

    assert enriched.manual_review_required is True
    assert enriched.manual_review_reasons
