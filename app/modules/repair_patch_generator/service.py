"""Generate conservative patch plans for low-risk repair scenarios."""

from app.core.models.change_models import PatchOperation, PatchPlan
from app.core.models.repair_models import FailureContext, RepairPlan


class RepairPatchGeneratorService:
    """Create bounded patch plans for repair-loop execution."""

    __test__ = False

    def build(
        self,
        context: FailureContext,
        repair_plan: RepairPlan,
        dry_run: bool = True,
    ) -> PatchPlan:
        if not repair_plan.patch_generation_allowed or not repair_plan.expected_changed_files:
            return PatchPlan(
                change_plan=None,
                operations=[],
                dry_run=dry_run,
                blocked=True,
                blocked_reasons=(
                    repair_plan.patch_generation_block_reasons
                    or ["Patch generation is not allowed for this repair plan."]
                ),
            )

        target_file = repair_plan.expected_changed_files[0]
        note = context.stderr_preview or repair_plan.goal
        operation = PatchOperation(
            file_path=target_file,
            operation_type="append",
            target_hint="repair-loop append",
            new_text=f"\n# repair-loop note: {note}\n",
            reason="Low-risk repair-loop patch placeholder.",
        )
        return PatchPlan(
            change_plan=None,
            operations=[operation],
            dry_run=dry_run,
            blocked=False,
            blocked_reasons=[],
            requires_confirmation=not dry_run,
        )
