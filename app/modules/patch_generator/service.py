"""Generate bounded patch plans."""

from app.core.models.change_models import ChangePlan, PatchOperation, PatchPlan


class PatchGeneratorService:
    """Generate simple, rule-based patch plans."""

    def build(self, change_plan: ChangePlan, dry_run: bool = True) -> PatchPlan:
        operations: list[PatchOperation] = []
        for candidate in change_plan.candidate_files:
            if not candidate.can_modify:
                continue
            operations.append(
                PatchOperation(
                    file_path=candidate.path,
                    operation_type="append",
                    target_hint="append controlled change note",
                    new_text="\n# TODO: controlled change placeholder\n",
                    reason=candidate.reason,
                )
            )
            break

        return PatchPlan(
            change_plan=change_plan,
            operations=operations,
            dry_run=dry_run,
            blocked=not operations,
            blocked_reasons=[] if operations else ["没有可安全修改的候选文件"],
        )
