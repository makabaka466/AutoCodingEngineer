from app.modules.change_planner.service import ChangePlannerService


def test_change_planner_builds_candidate_files(sample_task, sample_analysis, sample_scope):
    planner = ChangePlannerService()

    plan = planner.build(
        task=sample_task,
        analysis=sample_analysis,
        scope_control=sample_scope,
    )

    assert plan.task_summary
    assert plan.change_goal
    assert plan.candidate_files
    assert plan.candidate_files[0].reason


def test_change_planner_blocks_protected_or_forbidden_files(
    sample_task,
    sample_analysis,
    sample_scope,
):
    planner = ChangePlannerService()

    plan = planner.build(
        task=sample_task,
        analysis=sample_analysis,
        scope_control=sample_scope,
    )

    blocked = [item for item in plan.candidate_files if not item.can_modify]
    assert blocked
    assert blocked[0].block_reasons
