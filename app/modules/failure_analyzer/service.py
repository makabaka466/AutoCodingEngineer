"""Analyze failed verification runs and decide if repair is safe."""

from app.core.models.repair_models import FailureAnalysis, FailureContext
from app.modules.failure_analyzer.prompt import build_failure_analysis_prompt
from app.tools.json_extractor import extract_json_payload
from app.tools.ollama_client import OllamaClient


class FailureAnalyzerService:
    """Build structured failure analysis from saved verification evidence."""

    __test__ = False

    def __init__(self, client: OllamaClient | None = None) -> None:
        self.client = client or OllamaClient()

    def analyze(
        self,
        context: FailureContext,
        llm_enabled: bool = False,
    ) -> FailureAnalysis:
        base = self._analyze_with_rules(context)
        if not llm_enabled:
            return base

        prompt = build_failure_analysis_prompt(context, base)
        client_result = self.client.generate(prompt)
        if not client_result.success:
            base.llm_error_message = client_result.error_message
            return base

        payload = extract_json_payload(client_result.output_text)
        if payload is None:
            base.llm_error_message = "LLM output could not be parsed as JSON."
            return base

        merged = base.model_copy(deep=True)
        merged.summary = payload.get("summary", merged.summary)
        merged.likely_causes.extend(
            item for item in payload.get("likely_causes", []) if item not in merged.likely_causes
        )
        merged.related_files.extend(
            item for item in payload.get("related_files", []) if item not in merged.related_files
        )
        merged.suggested_actions.extend(
            item
            for item in payload.get("suggested_actions", [])
            if item not in merged.suggested_actions
        )
        merged.auto_repair_block_reasons.extend(
            item
            for item in payload.get("auto_repair_block_reasons", [])
            if item not in merged.auto_repair_block_reasons
        )
        merged.uncertainties.extend(
            item for item in payload.get("uncertainties", []) if item not in merged.uncertainties
        )
        merged.is_related_to_current_change = payload.get(
            "is_related_to_current_change",
            merged.is_related_to_current_change,
        )
        merged.confidence = float(payload.get("confidence", merged.confidence))
        merged.can_auto_repair = bool(payload.get("can_auto_repair", merged.can_auto_repair))
        merged.need_human_confirmation = bool(
            payload.get("need_human_confirmation", merged.need_human_confirmation)
        )
        merged.llm_used = True
        return merged

    def _analyze_with_rules(self, context: FailureContext) -> FailureAnalysis:
        categories = context.failure_categories or ["unknown_error"]
        category = categories[0]

        summary = f"Verification failed with category: {category}."
        likely_causes: list[str] = []
        suggested_actions: list[str] = []
        block_reasons: list[str] = []
        can_auto_repair = False
        need_human_confirmation = True
        is_related_to_current_change = bool(context.changed_files)
        confidence = 0.5

        if category == "guard_blocked":
            summary = "Test command was blocked by command guard."
            block_reasons.append("Command guard rejected the verification command.")
            suggested_actions.append(
                "Inspect the test command configuration or test_profiles.yaml."
            )
            confidence = 0.95
        elif category == "command_not_found":
            summary = "A required test command is not available in the current environment."
            block_reasons.append(
                "Missing executable requires environment setup, not code repair."
            )
            suggested_actions.append(
                "Install the missing dependency or activate the correct runtime."
            )
            confidence = 0.95
        elif category == "timeout":
            summary = "Verification timed out before completing."
            block_reasons.append(
                "Timeout failures require manual investigation before code changes."
            )
            suggested_actions.append(
                "Inspect hangs, loops, or raise the timeout for manual validation."
            )
            confidence = 0.9
        elif category == "lint_failed":
            summary = "Static analysis reported a low-risk lint issue."
            likely_causes.append(
                context.stderr_preview or "Lint output indicates a local code issue."
            )
            suggested_actions.append(
                "Apply a minimal lint-focused repair inside the changed files."
            )
            can_auto_repair = bool(context.changed_files)
            need_human_confirmation = False
            confidence = 0.85
        elif category == "build_failed":
            summary = "Build or type validation failed."
            likely_causes.append(
                context.stderr_preview or "Build output indicates a localized error."
            )
            suggested_actions.append("Inspect the changed files for syntax or type issues.")
            can_auto_repair = bool(context.changed_files)
            confidence = 0.75
        elif category == "test_failed":
            summary = "Tests failed after the current change and need impact review."
            likely_causes.append(
                "Behavioral regressions may have been introduced by the current change."
            )
            suggested_actions.append(
                "Review failing assertions against the current diff before repairing."
            )
            confidence = 0.65
        else:
            summary = "Verification failed with an unclassified error."
            block_reasons.append("Failure category is unknown, so automatic repair is blocked.")
            suggested_actions.append("Review the failure logs manually before any repair attempt.")
            confidence = 0.4

        return FailureAnalysis(
            summary=summary,
            failure_categories=categories,
            likely_causes=likely_causes,
            related_files=context.changed_files,
            is_related_to_current_change=is_related_to_current_change,
            confidence=confidence,
            can_auto_repair=can_auto_repair,
            auto_repair_block_reasons=block_reasons,
            suggested_actions=suggested_actions,
            need_human_confirmation=need_human_confirmation,
            uncertainties=list(context.uncertainties),
        )
