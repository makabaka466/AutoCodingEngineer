from app.core.models.analysis_result import AnalysisResult
from app.core.models.llm_models import LLMAnalysisResult
from app.modules.analysis_merger.service import AnalysisMergerService


def test_analysis_merger_keeps_rule_task_type_on_conflict():
    rule_analysis = AnalysisResult(
        task_type="bug_fix",
        task_type_reason="rule reason",
        task_summary="rule summary",
        risk_level="high",
        risk_reasons=["rule risk"],
    )
    llm_analysis = LLMAnalysisResult(
        enabled=True,
        success=True,
        summary="llm summary",
        task_type="new_feature",
        task_type_reason="llm reason",
        risks=["llm risk"],
        uncertainties=["llm uncertain"],
    )

    merged = AnalysisMergerService().merge(rule_analysis, llm_analysis)

    assert merged.task_type == "bug_fix"
    assert "llm uncertain" in merged.uncertainties
    assert merged.risk_level == "high"
