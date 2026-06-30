"""Scope analysis service."""

from app.config import get_settings
from app.core.enums import RiskLevel
from app.core.models.analysis_result import AnalysisResult, ScopeControl
from app.core.models.ranked_file import RankedFile
from app.core.models.task import Task
from app.tools.protected_rules_loader import load_protected_rules, match_protected_rules
from app.tools.search_tool import read_text_safe


class ScopeAnalyzerService:
    """Produce change boundaries and regression guidance."""

    def analyze(
        self,
        task: Task,
        analysis: AnalysisResult,
        ranked_files: list[RankedFile],
    ) -> ScopeControl:
        settings = get_settings()
        rules = load_protected_rules(settings.protected_rules_path)
        protected_logic = self._collect_protected_logic(task, ranked_files, rules)

        affected_scope = [f"相关文件：{item.path}" for item in ranked_files[:3]]
        if not affected_scope:
            affected_scope = [task.description]

        allowed_changes = ["相关模块内部分析逻辑", "必要的日志与报告输出", "任务相关测试代码"]
        forbidden_changes = ["无关业务模块", "接口输入输出契约", "数据库表结构"]
        compatibility_requirements = ["保持结果结构稳定"]
        regression_test_suggestions = ["验证其他无关文件不会被高分误召回"]
        test_suggestions = ["验证关键候选文件被正确召回", "验证分析结果包含边界字段"]

        description = task.description.lower()
        paths = " ".join(item.path.lower() for item in ranked_files)

        if "接口" in task.description or "controller" in paths:
            forbidden_changes.append("不得随意修改接口入参、返回结构和路由地址")
            compatibility_requirements.append("原有接口调用方式必须继续可用")
        if any(keyword in description for keyword in ["表", "sql", "数据库"]) or ".sql" in paths:
            forbidden_changes.append("不得随意修改表结构和历史数据")
            regression_test_suggestions.append("确认 SQL 的时间口径、参数口径和聚合口径")
        if "配置" in task.description or "appsettings" in paths or ".env" in paths:
            forbidden_changes.append("不得修改生产环境配置")
        if any(keyword in paths for keyword in ["service", "repository", "transaction", "upload"]):
            regression_test_suggestions.append("确认核心流程调用方和异常回退逻辑不受影响")

        if not protected_logic and any(
            keyword in paths for keyword in ["service", "repository", "transaction", "upload"]
        ):
            protected_logic.append(
                "核心业务流程保护：涉及 Service/Repository/Transaction/Upload 等核心逻辑"
            )

        if protected_logic and analysis.risk_level == RiskLevel.LOW.value:
            analysis.risk_level = RiskLevel.MEDIUM.value
            if "命中核心保护规则" not in analysis.risk_reasons:
                analysis.risk_reasons.append("命中核心保护规则")

        return ScopeControl(
            affected_scope=affected_scope,
            allowed_changes=list(dict.fromkeys(allowed_changes)),
            forbidden_changes=list(dict.fromkeys(forbidden_changes)),
            protected_logic=protected_logic,
            compatibility_requirements=list(dict.fromkeys(compatibility_requirements)),
            test_suggestions=list(dict.fromkeys(test_suggestions)),
            regression_test_suggestions=list(dict.fromkeys(regression_test_suggestions)),
        )

    def _collect_protected_logic(
        self,
        task: Task,
        ranked_files: list[RankedFile],
        rules,
    ) -> list[str]:
        project_root = task.project_path.resolve()
        matched_descriptions: list[str] = []
        for ranked_file in ranked_files[:10]:
            file_path = project_root / ranked_file.path
            file_text = read_text_safe(file_path) if file_path.exists() else ""
            for rule in match_protected_rules(ranked_file.path, file_text, rules):
                matched_descriptions.append(f"{rule.name}：{rule.description}")
        return list(dict.fromkeys(matched_descriptions))
