"""Plan whether a failed verification run can enter automatic repair."""

from app.core.models.change_models import CandidateChangeFile, DiffGuardResult
from app.core.models.repair_models import FailureAnalysis, RepairAction, RepairPlan


class RepairPlannerService:
    """Convert failure analysis into a bounded repair decision."""

    __test__ = False

    def build(
        self,
        round_no: int,
        failure_analysis: FailureAnalysis,
        candidate_files: list[CandidateChangeFile] | None = None,
        diff_guard_result: DiffGuardResult | None = None,
        max_rounds: int = 1,
    ) -> RepairPlan:
        blocked_reasons: list[str] = []
        candidate_files = candidate_files or []

        if round_no > max_rounds:
            blocked_reasons.append("Max repair rounds reached.")
        if not failure_analysis.can_auto_repair:
            blocked_reasons.extend(failure_analysis.auto_repair_block_reasons)
        if diff_guard_result is not None and not diff_guard_result.passed:
            blocked_reasons.append("Diff guard did not pass for the current change set.")
        if any(item.protected_level == "blocked" for item in candidate_files):
            blocked_reasons.append("Blocked protected files are never eligible for auto repair.")
        if any(item.protected_level == "high" for item in candidate_files):
            blocked_reasons.append(
                "High protected files are not eligible for auto repair by default."
            )

        should_apply_patch = not blocked_reasons and self._is_patchable_category(
            failure_analysis.failure_categories
        )
        patch_generation_allowed, patch_generation_block_reasons = (
            self._resolve_patch_generation(failure_analysis, blocked_reasons)
        )
        actions = self._build_actions(failure_analysis, should_apply_patch)
        plan = RepairPlan(
            round_no=round_no,
            goal=failure_analysis.summary,
            failure_analysis=failure_analysis,
            actions=actions,
            candidate_files=(
                failure_analysis.related_files
                or [item.path for item in candidate_files if item.can_modify]
            ),
            blocked=bool(blocked_reasons),
            blocked_reasons=blocked_reasons,
            risk_level=self._resolve_risk_level(failure_analysis.failure_categories),
            should_apply_patch=should_apply_patch,
            should_run_tests_after_repair=should_apply_patch,
            patch_generation_allowed=patch_generation_allowed,
            patch_generation_block_reasons=patch_generation_block_reasons,
            expected_changed_files=list(failure_analysis.related_files),
            uncertainties=list(failure_analysis.uncertainties),
        )
        return plan

    def _is_patchable_category(self, categories: list[str]) -> bool:
        return any(item in {"lint_failed", "build_failed", "test_failed"} for item in categories)

    def _resolve_risk_level(self, categories: list[str]) -> str:
        if "lint_failed" in categories:
            return "low"
        if "build_failed" in categories:
            return "medium"
        return "high"

    def _resolve_patch_generation(
        self,
        failure_analysis: FailureAnalysis,
        blocked_reasons: list[str],
    ) -> tuple[bool, list[str]]:
        if blocked_reasons:
            return False, list(blocked_reasons)
        categories = set(failure_analysis.failure_categories)
        if "lint_failed" in categories:
            return True, []
        if "build_failed" in categories:
            return True, []
        if "test_failed" in categories:
            return False, ["test_failed defaults to manual patch review in MVP-04.5."]
        return False, ["Patch generation is not allowed for the current failure category."]

    def _build_actions(
        self,
        failure_analysis: FailureAnalysis,
        should_apply_patch: bool,
    ) -> list[RepairAction]:
        if should_apply_patch:
            return [
                RepairAction(
                    action_type="patch",
                    target_file=(
                        failure_analysis.related_files[0]
                        if failure_analysis.related_files
                        else None
                    ),
                    reason="Low-risk repair is allowed for the current failure category.",
                    risk_level=self._resolve_risk_level(failure_analysis.failure_categories),
                    requires_human_confirmation=failure_analysis.need_human_confirmation,
                )
            ]
        return [
            RepairAction(
                action_type="manual_check",
                reason="Automatic repair is blocked; manual review is required.",
                risk_level="high",
                requires_human_confirmation=True,
            )
        ]
