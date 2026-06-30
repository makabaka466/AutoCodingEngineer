"""Decide whether a repair plan may be executed automatically."""

from app.core.models.change_models import CandidateChangeFile
from app.core.models.repair_models import FailureAnalysis, RepairPlan, RepairSafetyDecision


class RepairSafetyPolicyService:
    """Apply conservative repair execution policy rules."""

    __test__ = False

    BLOCKED_CATEGORIES = {"guard_blocked", "command_not_found", "timeout", "unknown_error"}

    def decide(
        self,
        failure_analysis: FailureAnalysis,
        repair_plan: RepairPlan,
        candidate_files: list[CandidateChangeFile],
        max_changed_files: int = 2,
    ) -> RepairSafetyDecision:
        reasons: list[str] = []
        warnings: list[str] = []
        categories = set(failure_analysis.failure_categories)

        if any(item in self.BLOCKED_CATEGORIES for item in categories):
            reasons.append("Failure category is blocked for automatic repair.")
            return RepairSafetyDecision(
                allowed=False,
                level="blocked",
                reasons=reasons,
            )
        if not failure_analysis.can_auto_repair:
            reasons.extend(
                failure_analysis.auto_repair_block_reasons or ["Auto repair is disabled."]
            )
            return RepairSafetyDecision(
                allowed=False,
                level="blocked",
                reasons=reasons,
            )
        if repair_plan.blocked:
            reasons.extend(repair_plan.blocked_reasons or ["Repair plan is blocked."])
            return RepairSafetyDecision(
                allowed=False,
                level="blocked",
                reasons=reasons,
            )
        if any(item.protected_level == "blocked" for item in candidate_files):
            reasons.append("Blocked protected files cannot be auto repaired.")
            return RepairSafetyDecision(
                allowed=False,
                level="blocked",
                reasons=reasons,
            )
        if any(item.protected_level == "high" for item in candidate_files):
            reasons.append("High protected files cannot be auto repaired by default.")
            return RepairSafetyDecision(
                allowed=False,
                level="blocked",
                reasons=reasons,
            )
        if len(repair_plan.expected_changed_files) > max_changed_files:
            reasons.append("Expected changed files exceed the low-risk execution limit.")
            return RepairSafetyDecision(
                allowed=False,
                level="blocked",
                reasons=reasons,
            )
        if failure_analysis.confidence < 0.6:
            reasons.append("Failure analysis confidence is too low for automatic repair.")
            return RepairSafetyDecision(
                allowed=False,
                level="manual_required",
                reasons=reasons,
            )
        if "test_failed" in categories:
            reasons.append("Test failures require manual confirmation by default.")
            return RepairSafetyDecision(
                allowed=False,
                level="manual_required",
                reasons=reasons,
            )
        if repair_plan.risk_level == "high":
            reasons.append("High-risk repair plans are blocked.")
            return RepairSafetyDecision(
                allowed=False,
                level="blocked",
                reasons=reasons,
            )
        if repair_plan.risk_level == "medium":
            reasons.append("Medium-risk repair plans require manual confirmation.")
            return RepairSafetyDecision(
                allowed=False,
                level="manual_required",
                reasons=reasons,
            )
        if not repair_plan.patch_generation_allowed:
            reasons.extend(
                repair_plan.patch_generation_block_reasons
                or ["Patch generation is not allowed for this repair plan."]
            )
            return RepairSafetyDecision(
                allowed=False,
                level="manual_required",
                reasons=reasons,
            )

        warnings.extend(repair_plan.patch_generation_block_reasons)
        return RepairSafetyDecision(
            allowed=True,
            level="allow",
            reasons=[],
            warnings=warnings,
        )
