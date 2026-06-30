"""Scope analysis service."""

from app.core.models.analysis_result import AnalysisResult, ScopeControl
from app.core.models.ranked_file import RankedFile
from app.core.models.task import Task


class ScopeAnalyzerService:
    """Produce change boundaries and regression guidance."""

    def analyze(
        self,
        task: Task,
        analysis: AnalysisResult,
        ranked_files: list[RankedFile],
    ) -> ScopeControl:
        del analysis
        affected_scope = [f"相关文件：{item.path}" for item in ranked_files[:3]]
        if not affected_scope:
            affected_scope = [task.description]
        return ScopeControl(
            affected_scope=affected_scope,
            allowed_changes=["相关模块内部分析逻辑", "必要的日志与报告输出"],
            forbidden_changes=["无关业务模块", "接口输入输出契约", "数据库表结构"],
            compatibility_requirements=["保留现有调用方式", "保持结果结构稳定"],
            test_suggestions=["验证关键候选文件被正确召回", "验证分析结果包含边界字段"],
            regression_test_suggestions=["验证其他无关文件不会被高分误召回"],
        )
