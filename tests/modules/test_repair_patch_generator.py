from app.core.models.repair_models import FailureAnalysis, FailureContext, RepairPlan
from app.modules.repair_patch_generator.service import RepairPatchGeneratorService


def test_repair_patch_generator_builds_low_risk_patch_for_lint_failure():
    context = FailureContext(
        project_path="demo",
        changed_files=["app/demo.py"],
        stderr_preview="F401 imported but unused",
    )
    analysis = FailureAnalysis(
        summary="lint issue",
        failure_categories=["lint_failed"],
        can_auto_repair=True,
        related_files=["app/demo.py"],
    )
    plan = RepairPlan(
        round_no=1,
        goal="repair lint issue",
        failure_analysis=analysis,
        actions=[],
        risk_level="low",
        patch_generation_allowed=True,
        expected_changed_files=["app/demo.py"],
    )

    patch_plan = RepairPatchGeneratorService().build(
        context=context,
        repair_plan=plan,
        dry_run=True,
    )

    assert patch_plan.blocked is False
    assert len(patch_plan.operations) == 1
    assert patch_plan.operations[0].operation_type in {"append", "replace", "create_file"}


def test_repair_patch_generator_does_not_generate_delete_or_move_operations():
    context = FailureContext(
        project_path="demo",
        changed_files=["tests/test_demo.py"],
    )
    analysis = FailureAnalysis(
        summary="test issue",
        failure_categories=["test_failed"],
        can_auto_repair=True,
        related_files=["tests/test_demo.py"],
    )
    plan = RepairPlan(
        round_no=1,
        goal="review test issue",
        failure_analysis=analysis,
        actions=[],
        risk_level="high",
        patch_generation_allowed=False,
        patch_generation_block_reasons=["test_failed defaults to manual patch review in MVP-04.5."],
    )

    patch_plan = RepairPatchGeneratorService().build(
        context=context,
        repair_plan=plan,
        dry_run=True,
    )

    assert patch_plan.blocked is True
    assert patch_plan.operations == []
