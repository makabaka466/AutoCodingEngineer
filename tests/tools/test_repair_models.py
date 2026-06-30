from app.core.models.repair_models import FailureAnalysis, FailureContext, RepairPlan


def test_failure_context_defaults_are_safe():
    context = FailureContext(project_path="demo")

    assert context.failed_commands == []
    assert context.failure_categories == []
    assert context.changed_files == []


def test_repair_plan_defaults_do_not_apply_patch():
    analysis = FailureAnalysis(
        summary="manual review required",
        failure_categories=["unknown_error"],
    )

    plan = RepairPlan(
        round_no=1,
        goal="inspect failure",
        failure_analysis=analysis,
        actions=[],
    )

    assert plan.should_apply_patch is False
    assert plan.should_run_tests_after_repair is True
