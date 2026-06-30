"""Task analysis service."""

from app.core.enums import RiskLevel, TaskType
from app.core.models.analysis_result import AnalysisResult
from app.core.models.ranked_file import RankedFile
from app.core.models.task import Task


class TaskAnalyzerService:
    """Analyze a task against ranked files."""

    def analyze(self, task: Task, ranked_files: list[RankedFile]) -> AnalysisResult:
        description = task.description.lower()
        task_type = self._infer_task_type(description, ranked_files)
        task_type_reason = self._build_task_type_reason(description, ranked_files, task_type)
        risk_level, risk_reasons = self._infer_risk_level(description, ranked_files)
        summary = f"分析任务：{task.description}"
        root_causes = (
            ["上传事务或异常处理存在不一致", "多表写入可能缺少一致性保护"]
            if "上传" in task.description
            else ["需要进一步定位根因"]
        )
        solution_plan = [
            "定位最相关的接口入口、控制器和服务实现",
            "检查多处写入逻辑是否存在部分成功部分失败",
            "结合命中的代码片段确认事务、异常和日志处理边界",
        ]
        required_resources = ["接口请求样例", "历史错误日志"]
        uncertainties = self._build_uncertainties(task, ranked_files)

        return AnalysisResult(
            task_type=task_type.value,
            task_type_reason=task_type_reason,
            task_summary=summary,
            related_files=ranked_files[:10],
            possible_root_causes=root_causes,
            solution_plan=solution_plan,
            required_resources=required_resources,
            risk_level=risk_level.value,
            risk_reasons=risk_reasons,
            uncertainties=uncertainties,
        )

    def _infer_task_type(self, description: str, ranked_files: list[RankedFile]) -> TaskType:
        file_paths = " ".join(item.path.lower() for item in ranked_files)
        file_types = {item.file_type for item in ranked_files}
        if any(keyword in description for keyword in ["修复", "失败", "异常", "缺失", "错误"]):
            return TaskType.BUG_FIX
        if any(keyword in description for keyword in ["新增", "添加", "开发", "支持"]):
            return TaskType.NEW_FEATURE
        if any(keyword in description for keyword in ["重构", "优化结构"]):
            return TaskType.REFACTOR
        sql_keywords = ["sql", "表", "字段", "查询", "报表"]
        config_keywords = ["配置", "连接串", "端口", "环境变量"]
        if any(keyword in description for keyword in sql_keywords) or ".sql" in file_types:
            return TaskType.SQL_CHANGE
        if any(keyword in description for keyword in config_keywords) or "config" in file_paths:
            return TaskType.CONFIG_CHANGE
        if "接口" in description or "controller" in file_paths:
            return TaskType.API_CHANGE
        if "文档" in description or "readme" in file_paths:
            return TaskType.DOCUMENT_TASK
        return TaskType.UNKNOWN

    def _build_task_type_reason(
        self,
        description: str,
        ranked_files: list[RankedFile],
        task_type: TaskType,
    ) -> str:
        top_paths = ", ".join(item.path for item in ranked_files[:2]) or "无明显相关文件"
        if task_type is TaskType.BUG_FIX:
            return f"任务描述包含修复/失败/缺失特征，且相关文件命中 {top_paths}。"
        if task_type is TaskType.SQL_CHANGE:
            return f"任务描述包含表、查询或 SQL 特征，相关文件命中 {top_paths}。"
        if task_type is TaskType.CONFIG_CHANGE:
            return f"任务描述或路径包含配置特征，相关文件命中 {top_paths}。"
        if task_type is TaskType.API_CHANGE:
            return f"任务描述包含接口特征，相关文件命中 {top_paths}。"
        if task_type is TaskType.NEW_FEATURE:
            return f"任务描述包含新增/支持特征，相关文件命中 {top_paths}。"
        return f"根据任务描述和当前命中文件 {top_paths} 做出的保守判断。"

    def _infer_risk_level(
        self,
        description: str,
        ranked_files: list[RankedFile],
    ) -> tuple[RiskLevel, list[str]]:
        reasons: list[str] = []
        file_paths = " ".join(item.path.lower() for item in ranked_files)
        if "上传" in description or "upload" in file_paths:
            reasons.append("任务涉及上传接口")
        if any(keyword in description for keyword in ["表", "事务", "写入", "缺失"]):
            reasons.append("任务可能涉及多表写入一致性")
        risk_path_keywords = ["controller", "service", "config", "appsettings"]
        if any(keyword in file_paths for keyword in risk_path_keywords):
            reasons.append("相关文件命中控制器、服务或配置路径")

        if any(keyword in description for keyword in ["删除", "更新", "事务", "生产配置"]):
            return RiskLevel.HIGH, reasons or ["任务涉及高风险变更特征"]
        if reasons:
            return RiskLevel.MEDIUM, reasons
        return RiskLevel.LOW, ["当前仅命中文档或低风险特征"]

    def _build_uncertainties(self, task: Task, ranked_files: list[RankedFile]) -> list[str]:
        uncertainties: list[str] = []
        if not ranked_files:
            uncertainties.append("相关文件命中较少，可能需要人工补充入口文件。")
        if not task.error_logs:
            uncertainties.append("任务描述未提供完整错误日志。")
        uncertainties.append("未读取数据库表结构，无法确认字段约束。")
        uncertainties.append("未执行项目，无法确认运行时行为。")
        return uncertainties
