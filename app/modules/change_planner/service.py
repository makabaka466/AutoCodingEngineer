"""Build bounded change plans from analysis results."""

from app.core.models.analysis_result import AnalysisResult, ScopeControl
from app.core.models.change_models import CandidateChangeFile, ChangePlan
from app.core.models.task import Task


class ChangePlannerService:
    """Convert analysis output into a bounded change plan."""

    def build(
        self,
        task: Task,
        analysis: AnalysisResult,
        scope_control: ScopeControl,
    ) -> ChangePlan:
        candidate_files: list[CandidateChangeFile] = []
        protected_paths = " ".join(scope_control.protected_logic).lower()

        for ranked_file in analysis.related_files[:10]:
            block_reasons: list[str] = []
            lowered_path = ranked_file.path.lower()
            if "config" in lowered_path or "appsettings" in lowered_path:
                block_reasons.append("命中高风险配置文件")
            if "controller" in lowered_path and "接口兼容性保护".lower() in protected_paths:
                block_reasons.append("命中接口兼容保护，需要人工确认")

            candidate_files.append(
                CandidateChangeFile(
                    path=ranked_file.path,
                    reason=ranked_file.reason,
                    score=ranked_file.score,
                    can_modify=not block_reasons,
                    block_reasons=block_reasons,
                    related_evidence=[
                        line.text for line in ranked_file.matched_lines[:3]
                    ] or ranked_file.matched_keywords[:3],
                )
            )

        return ChangePlan(
            task_summary=analysis.task_summary,
            change_goal=f"围绕任务“{task.description}”生成受控修改计划",
            candidate_files=candidate_files,
            allowed_changes=scope_control.allowed_changes,
            forbidden_changes=scope_control.forbidden_changes,
            protected_logic=scope_control.protected_logic,
            risk_level=analysis.risk_level,
            risk_reasons=analysis.risk_reasons,
            require_human_confirmation=True,
            uncertainties=analysis.uncertainties,
        )
