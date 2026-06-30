from app.core.models.change_models import CandidateChangeFile
from app.core.models.repair_models import FailureAnalysis, RepairPlan
from app.modules.repair_safety_policy.service import RepairSafetyPolicyService


def _build_plan(analysis: FailureAnalysis, risk_level: str = "low") -> RepairPlan:
    return RepairPlan(
        round_no=1,
        goal="demo",
        failure_analysis=analysis,
        actions=[],
        risk_level=risk_level,
        patch_generation_allowed=True,
        expected_changed_files=list(analysis.related_files),
    )


def test_repair_safety_policy_allows_low_risk_lint_repair():
    analysis = FailureAnalysis(
        summary="lint issue",
        failure_categories=["lint_failed"],
        can_auto_repair=True,
        related_files=["app/demo.py"],
        confidence=0.9,
    )
    plan = _build_plan(analysis, risk_level="low")

    result = RepairSafetyPolicyService().decide(
        failure_analysis=analysis,
        repair_plan=plan,
        candidate_files=[
            CandidateChangeFile(
                path="app/demo.py",
                reason="demo",
                score=0.8,
                can_modify=True,
            )
        ],
        max_changed_files=2,
    )

    assert result.allowed is True
    assert result.level == "allow"


def test_repair_safety_policy_requires_manual_confirmation_for_medium_risk_build():
    analysis = FailureAnalysis(
        summary="build issue",
        failure_categories=["build_failed"],
        can_auto_repair=True,
        related_files=["app/demo.py"],
        confidence=0.8,
    )
    plan = _build_plan(analysis, risk_level="medium")

    result = RepairSafetyPolicyService().decide(
        failure_analysis=analysis,
        repair_plan=plan,
        candidate_files=[],
    )

    assert result.allowed is False
    assert result.level == "manual_required"


def test_repair_safety_policy_defaults_test_failures_to_manual_required():
    analysis = FailureAnalysis(
        summary="test issue",
        failure_categories=["test_failed"],
        can_auto_repair=True,
        related_files=["tests/test_demo.py"],
        confidence=0.7,
    )
    plan = _build_plan(analysis, risk_level="low")

    result = RepairSafetyPolicyService().decide(
        failure_analysis=analysis,
        repair_plan=plan,
        candidate_files=[],
    )

    assert result.allowed is False
    assert result.level == "manual_required"


def test_repair_safety_policy_blocks_guard_blocked_repairs():
    analysis = FailureAnalysis(
        summary="blocked",
        failure_categories=["guard_blocked"],
        can_auto_repair=False,
        confidence=0.95,
    )
    plan = _build_plan(analysis, risk_level="high")

    result = RepairSafetyPolicyService().decide(
        failure_analysis=analysis,
        repair_plan=plan,
        candidate_files=[],
    )

    assert result.allowed is False
    assert result.level == "blocked"


def test_repair_safety_policy_blocks_high_protected_repairs():
    analysis = FailureAnalysis(
        summary="lint issue",
        failure_categories=["lint_failed"],
        can_auto_repair=True,
        related_files=["app/secure.py"],
        confidence=0.9,
    )
    plan = _build_plan(analysis, risk_level="low")

    result = RepairSafetyPolicyService().decide(
        failure_analysis=analysis,
        repair_plan=plan,
        candidate_files=[
            CandidateChangeFile(
                path="app/secure.py",
                reason="demo",
                score=0.8,
                can_modify=True,
                protected_level="high",
            )
        ],
    )

    assert result.allowed is False
    assert result.level == "blocked"
