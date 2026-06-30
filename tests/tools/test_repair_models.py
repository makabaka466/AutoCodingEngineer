from app.core.models.repair_models import (
    FailureAnalysis,
    FailureContext,
    RepairPlan,
    RepairRoundResult,
)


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


def test_repair_plan_tracks_patch_generation_controls():
    analysis = FailureAnalysis(
        summary="lint issue",
        failure_categories=["lint_failed"],
    )

    plan = RepairPlan(
        round_no=1,
        goal="repair lint issue",
        failure_analysis=analysis,
        actions=[],
    )

    assert plan.patch_generation_allowed is False
    assert plan.patch_generation_block_reasons == []
    assert plan.expected_changed_files == []
    assert plan.expected_diff_line_limit == 80


def test_repair_round_result_tracks_guard_and_patch_outputs():
    analysis = FailureAnalysis(
        summary="lint issue",
        failure_categories=["lint_failed"],
    )
    plan = RepairPlan(
        round_no=1,
        goal="repair lint issue",
        failure_analysis=analysis,
        actions=[],
    )

    result = RepairRoundResult(
        round_no=1,
        failure_analysis=analysis,
        repair_plan=plan,
    )

    assert result.patch_apply_result_path is None
    assert result.diff_guard_passed is None
    assert result.diff_guard_errors == []
