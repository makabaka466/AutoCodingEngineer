from app.core.models.change_models import CandidateChangeFile, DiffGuardResult
from app.core.models.repair_models import FailureAnalysis
from app.modules.repair_planner.service import RepairPlannerService


def test_repair_planner_blocks_when_auto_repair_is_not_allowed():
    analysis = FailureAnalysis(
        summary="blocked",
        failure_categories=["timeout"],
        can_auto_repair=False,
        auto_repair_block_reasons=["timeout requires manual investigation"],
    )

    result = RepairPlannerService().build(round_no=1, failure_analysis=analysis)

    assert result.blocked is True
    assert result.should_apply_patch is False
    assert "timeout requires manual investigation" in result.blocked_reasons


def test_repair_planner_generates_low_risk_lint_repair_plan():
    analysis = FailureAnalysis(
        summary="lint issue",
        failure_categories=["lint_failed"],
        can_auto_repair=True,
        related_files=["app/demo.py"],
        confidence=0.9,
        need_human_confirmation=False,
    )

    result = RepairPlannerService().build(round_no=1, failure_analysis=analysis)

    assert result.blocked is False
    assert result.should_apply_patch is True
    assert result.candidate_files == ["app/demo.py"]
    assert result.actions[0].action_type == "patch"
    assert result.patch_generation_allowed is True
    assert result.expected_changed_files == ["app/demo.py"]


def test_repair_planner_blocks_when_high_protected_file_is_in_scope():
    analysis = FailureAnalysis(
        summary="lint issue",
        failure_categories=["lint_failed"],
        can_auto_repair=True,
        related_files=["app/secure.py"],
    )
    candidate = CandidateChangeFile(
        path="app/secure.py",
        reason="demo",
        score=0.8,
        can_modify=True,
        protected_level="high",
    )

    result = RepairPlannerService().build(
        round_no=1,
        failure_analysis=analysis,
        candidate_files=[candidate],
    )

    assert result.blocked is True
    assert any("high protected" in item.lower() for item in result.blocked_reasons)


def test_repair_planner_blocks_when_diff_guard_failed():
    analysis = FailureAnalysis(
        summary="lint issue",
        failure_categories=["lint_failed"],
        can_auto_repair=True,
        related_files=["app/demo.py"],
    )
    guard_result = DiffGuardResult(passed=False, errors=["out of scope change detected"])

    result = RepairPlannerService().build(
        round_no=1,
        failure_analysis=analysis,
        diff_guard_result=guard_result,
    )

    assert result.blocked is True
    assert any("diff guard" in item.lower() for item in result.blocked_reasons)


def test_repair_planner_blocks_when_round_limit_is_reached():
    analysis = FailureAnalysis(
        summary="lint issue",
        failure_categories=["lint_failed"],
        can_auto_repair=True,
    )

    result = RepairPlannerService().build(
        round_no=2,
        max_rounds=1,
        failure_analysis=analysis,
    )

    assert result.blocked is True
    assert any("max repair rounds" in item.lower() for item in result.blocked_reasons)


def test_repair_planner_blocks_patch_generation_for_test_failures():
    analysis = FailureAnalysis(
        summary="test issue",
        failure_categories=["test_failed"],
        can_auto_repair=True,
        related_files=["tests/test_demo.py"],
    )

    result = RepairPlannerService().build(
        round_no=1,
        failure_analysis=analysis,
    )

    assert result.patch_generation_allowed is False
    assert any("test_failed" in item for item in result.patch_generation_block_reasons)
