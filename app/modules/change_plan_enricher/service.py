"""Enrich standardized change plans with execution-oriented metadata."""

from __future__ import annotations

from app.core.models.analysis_result import AnalysisResult, ScopeControl
from app.core.models.change_plan_models import ChangePlan, ChangeTarget


class ChangePlanEnricherService:
    """Add semantic detail to a base change plan built from analysis output."""

    VALID_INTENTS = {
        "add_feature",
        "fix_bug",
        "refactor",
        "update_test",
        "update_docs",
        "update_config",
        "update_cli",
        "update_report",
        "unknown",
    }

    def enrich(
        self,
        plan: ChangePlan,
        analysis: AnalysisResult,
        scope: ScopeControl,
    ) -> ChangePlan:
        plan.plan_id = plan.plan_id or plan.task_id.replace("task", "plan", 1)
        plan.task_type = getattr(analysis, "task_type", plan.task_type)
        plan.task_type_reason = getattr(analysis, "task_type_reason", plan.task_type_reason)
        plan.global_risk_level = self._infer_global_risk_level(plan, analysis)
        plan.rollback_strategy = self._build_rollback_strategy(plan)
        plan.requires_tests = True
        if not plan.test_commands:
            plan.test_commands = self._build_test_commands(plan, scope)
        if not plan.targets:
            plan.targets = [
                self._build_target(file_path, analysis, scope)
                for file_path in plan.allowed_files
            ]
        else:
            plan.targets = [
                self._enrich_target(target, analysis, scope)
                for target in plan.targets
            ]
        manual_review_reasons = list(plan.manual_review_reasons)
        if getattr(analysis, "risk_level", "medium") == "high":
            manual_review_reasons.append("High-risk analysis result requires manual review.")
        if len(plan.allowed_files) > plan.max_changed_files:
            manual_review_reasons.append("Allowed file count exceeds max_changed_files boundary.")
        if any(target.manual_review_required for target in plan.targets):
            for target in plan.targets:
                manual_review_reasons.extend(target.manual_review_reasons)
        plan.manual_review_reasons = self._dedupe(manual_review_reasons)
        plan.manual_review_required = bool(plan.manual_review_reasons)
        plan.warnings = self._dedupe(plan.warnings + list(getattr(analysis, "uncertainties", [])))
        plan.risks = self._dedupe(plan.risks + list(getattr(analysis, "risk_reasons", [])))
        if not plan.allowed_files:
            plan.blocked = True
            plan.blocked_reasons = self._dedupe(
                plan.blocked_reasons + ["No allowed_files available for a change plan."]
            )
        return plan

    def _build_target(
        self,
        file_path: str,
        analysis: AnalysisResult,
        scope: ScopeControl,
    ) -> ChangeTarget:
        ranked = next((item for item in analysis.related_files if item.path == file_path), None)
        reason = ranked.reason if ranked is not None else "Derived from analysis result."
        evidence = []
        target_symbols = []
        confidence = getattr(ranked, "score", 0.4) if ranked is not None else 0.4
        if ranked is not None:
            evidence = [
                f"L{line.line_no}: {line.text}"
                for line in getattr(ranked, "matched_lines", [])[:3]
            ]
            target_symbols = [
                line.text.split("(")[0].strip()
                for line in getattr(ranked, "matched_lines", [])[:2]
            ]
        edit_intent = self._infer_edit_intent(file_path, getattr(analysis, "task_type", "unknown"))
        risk_level = self._infer_target_risk(
            file_path,
            getattr(analysis, "risk_level", "medium"),
            list(getattr(analysis, "risk_reasons", [])),
        )
        test_suggestions = self._build_target_test_suggestions(file_path, scope)
        manual_review_reasons = self._build_target_manual_review_reasons(file_path, risk_level)
        return ChangeTarget(
            path=file_path,
            reason=reason,
            edit_intent=edit_intent,
            target_symbols=[item for item in target_symbols if item],
            allowed_operations=self._infer_allowed_operations(file_path, edit_intent),
            risk_level=risk_level,
            test_suggestions=test_suggestions,
            rollback_hint=f"Restore {file_path} from backup if execution fails.",
            manual_review_required=bool(manual_review_reasons),
            manual_review_reasons=manual_review_reasons,
            confidence=round(min(max(confidence, 0.0), 1.0), 2),
            evidence=evidence,
        )

    def _enrich_target(
        self,
        target: ChangeTarget,
        analysis: AnalysisResult,
        scope: ScopeControl,
    ) -> ChangeTarget:
        enriched = self._build_target(target.path, analysis, scope)
        if target.reason:
            enriched.reason = target.reason
        if target.target_symbols:
            enriched.target_symbols = target.target_symbols
        if target.allowed_operations:
            enriched.allowed_operations = target.allowed_operations
        return enriched

    def _infer_edit_intent(self, file_path: str, task_type: str) -> str:
        lowered = file_path.lower()
        if "tests/" in lowered or lowered.startswith("tests/"):
            return "update_test"
        if "docs/" in lowered or lowered.endswith(".md"):
            return "update_docs"
        if lowered.endswith("app/cli.py") or "/cli" in lowered:
            return "update_cli"
        if "report" in lowered:
            return "update_report"
        if "config" in lowered or lowered.endswith(".json"):
            return "update_config"
        if task_type == "bug_fix":
            return "fix_bug"
        if task_type == "feature":
            return "add_feature"
        if task_type == "refactor":
            return "refactor"
        return "unknown"

    def _infer_target_risk(
        self,
        file_path: str,
        default_risk: str,
        risk_reasons: list[str],
    ) -> str:
        lowered = file_path.lower()
        risk = default_risk
        medium_parts = ["pipelines/", "core/models", "repair_", "git_", "patch_"]
        if any(part in lowered for part in medium_parts):
            risk = "medium" if risk == "low" else risk
        if any(
            token in " ".join(risk_reasons).lower()
            for token in ["delete", "refactor", "batch"]
        ):
            risk = "high"
        return risk

    def _build_target_test_suggestions(self, file_path: str, scope: ScopeControl) -> list[str]:
        suggestions = list(scope.test_suggestions) + list(scope.regression_test_suggestions)
        lowered = file_path.lower()
        if "tests/" in lowered:
            suggestions.append("Run targeted pytest selection for updated tests.")
        elif lowered.endswith(".py"):
            suggestions.append("Run python -m pytest -v")
            suggestions.append("Run python -m ruff check .")
        elif lowered.endswith(".md"):
            suggestions.append("Review generated Markdown output manually.")
        return self._dedupe(suggestions)

    def _build_target_manual_review_reasons(self, file_path: str, risk_level: str) -> list[str]:
        reasons = []
        lowered = file_path.lower()
        if risk_level == "high":
            reasons.append(f"{file_path} is marked high risk.")
        if "pipelines/" in lowered or "core/models" in lowered:
            reasons.append(f"{file_path} touches orchestration or core models.")
        return self._dedupe(reasons)

    def _infer_allowed_operations(self, file_path: str, edit_intent: str) -> list[str]:
        lowered = file_path.lower()
        operations = ["read", "update"]
        if edit_intent in {"update_docs", "update_report"} or lowered.endswith(".md"):
            operations.append("append")
        if "tests/" in lowered:
            operations.append("append")
        return self._dedupe(operations)

    def _build_test_commands(self, plan: ChangePlan, scope: ScopeControl) -> list[str]:
        commands = []
        if plan.requires_tests or scope.test_suggestions:
            commands.append("python -m pytest -v")
        commands.append("python -m ruff check .")
        return self._dedupe(commands)

    def _build_rollback_strategy(self, plan: ChangePlan) -> str:
        if plan.rollback_required:
            return "Restore changed files from outputs/backups/<task_id>/ before retrying."
        return "No rollback strategy required."

    def _infer_global_risk_level(self, plan: ChangePlan, analysis: AnalysisResult) -> str:
        levels = [getattr(analysis, "risk_level", "medium")] + [
            target.risk_level for target in plan.targets
        ]
        if "high" in levels:
            return "high"
        if "medium" in levels:
            return "medium"
        return "low"

    def _dedupe(self, items: list[str]) -> list[str]:
        deduped: list[str] = []
        seen: set[str] = set()
        for item in items:
            normalized = item.strip()
            if normalized and normalized not in seen:
                deduped.append(normalized)
                seen.add(normalized)
        return deduped
