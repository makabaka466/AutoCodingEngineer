from app.modules.change_planner.service import ChangePlannerService
from app.modules.patch_generator.service import PatchGeneratorService


def test_patch_generator_creates_patch_plan_for_dry_run(
    sample_task,
    sample_analysis,
    sample_scope,
):
    change_plan = ChangePlannerService().build(
        task=sample_task,
        analysis=sample_analysis,
        scope_control=sample_scope,
    )

    patch_plan = PatchGeneratorService().build(change_plan=change_plan, dry_run=True)

    assert patch_plan.dry_run is True
    assert patch_plan.operations
