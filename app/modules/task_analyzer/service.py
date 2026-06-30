"""Task analysis service."""

from app.core.enums import RiskLevel, TaskType
from app.core.models.analysis_result import AnalysisResult
from app.core.models.ranked_file import RankedFile
from app.core.models.task import Task


class TaskAnalyzerService:
    """Analyze a task against ranked files."""

    def analyze(self, task: Task, ranked_files: list[RankedFile]) -> AnalysisResult:
        description = task.description.lower()
        task_type = self._infer_task_type(description)
        risk_level = self._infer_risk_level(description, ranked_files)
        summary = f"分析任务：{task.description}"
        root_causes = (
            ["上传事务或异常处理存在不一致"]
            if "上传" in task.description
            else ["需要进一步定位根因"]
        )
        solution_plan = [
            "定位最相关的上传入口和服务实现",
            "检查多处写入逻辑是否存在部分成功部分失败",
            "补充日志和边界校验",
        ]
        required_resources = ["接口请求样例", "历史错误日志"]
        uncertainties = ["尚未执行真实业务代码"] if not ranked_files else []

        return AnalysisResult(
            task_type=task_type.value,
            task_summary=summary,
            related_files=ranked_files[:5],
            possible_root_causes=root_causes,
            solution_plan=solution_plan,
            required_resources=required_resources,
            risk_level=risk_level.value,
            uncertainties=uncertainties,
        )

    def _infer_task_type(self, description: str) -> TaskType:
        if "修复" in description or "bug" in description:
            return TaskType.BUG_FIX
        if "新增" in description:
            return TaskType.NEW_FEATURE
        if "重构" in description:
            return TaskType.REFACTOR
        if "sql" in description or "数据库" in description:
            return TaskType.SQL_CHANGE
        if "接口" in description:
            return TaskType.API_CHANGE
        return TaskType.UNKNOWN

    def _infer_risk_level(self, description: str, ranked_files: list[RankedFile]) -> RiskLevel:
        if "表" in description and "接口" in description:
            return RiskLevel.HIGH if len(ranked_files) > 1 else RiskLevel.MEDIUM
        return RiskLevel.LOW
