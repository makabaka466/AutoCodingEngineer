from app.modules.branch_planner.service import BranchPlannerService


def test_branch_planner_generates_safe_branch_name() -> None:
    plan = BranchPlannerService().build("Fix upload API timeout bug")

    assert plan.branch_name == "fix/fix-upload-api-timeout-bug"
    assert plan.prefix == "fix"


def test_branch_planner_falls_back_when_slug_cannot_be_built() -> None:
    plan = BranchPlannerService().build("修复问题")

    assert plan.branch_name == "fix/work-item"
