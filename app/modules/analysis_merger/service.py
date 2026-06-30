"""Merge rule-based and optional LLM-assisted analysis safely."""

from app.core.models.analysis_result import AnalysisResult
from app.core.models.llm_models import LLMAnalysisResult


class AnalysisMergerService:
    """Merge rule analysis with optional LLM analysis while preserving safety."""

    __test__ = False

    def merge(
        self,
        rule_analysis: AnalysisResult,
        llm_analysis: LLMAnalysisResult,
    ) -> AnalysisResult:
        merged = rule_analysis.model_copy(deep=True)
        if not llm_analysis.success:
            return merged

        if llm_analysis.summary:
            merged.task_summary = llm_analysis.summary
        merged.possible_root_causes.extend(
            item
            for item in llm_analysis.possible_root_causes
            if item not in merged.possible_root_causes
        )
        merged.solution_plan.extend(
            item
            for item in llm_analysis.suggested_solution_plan
            if item not in merged.solution_plan
        )
        merged.required_resources.extend(
            item
            for item in llm_analysis.required_resources
            if item not in merged.required_resources
        )
        merged.risk_reasons.extend(
            item for item in llm_analysis.risks if item not in merged.risk_reasons
        )
        merged.uncertainties.extend(
            item for item in llm_analysis.uncertainties if item not in merged.uncertainties
        )
        if llm_analysis.task_type and llm_analysis.task_type != merged.task_type:
            merged.uncertainties.append(
                "LLM suggested "
                f"task_type={llm_analysis.task_type} "
                f"but rule result kept {merged.task_type}."
            )
        return merged
