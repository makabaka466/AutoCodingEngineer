"""Optional LLM-assisted task analysis."""

from app.core.models.analysis_result import AnalysisResult
from app.core.models.llm_models import LLMAnalysisResult
from app.core.models.project_summary import ProjectSummary
from app.core.models.task import Task
from app.modules.llm_task_analyzer.prompt import build_llm_task_prompt
from app.tools.json_extractor import extract_json_payload
from app.tools.ollama_client import OllamaClient


class LLMTaskAnalyzerService:
    """Run an optional local-model analysis pass."""

    __test__ = False

    def __init__(self, client: OllamaClient | None = None) -> None:
        self.client = client or OllamaClient()

    def analyze(
        self,
        task: Task,
        rule_analysis: AnalysisResult,
        project_summary: ProjectSummary,
    ) -> LLMAnalysisResult:
        prompt = build_llm_task_prompt(task, rule_analysis, project_summary)
        client_result = self.client.generate(prompt)
        if not client_result.success:
            return LLMAnalysisResult(
                enabled=True,
                success=False,
                error_message=client_result.error_message,
            )

        payload = extract_json_payload(client_result.output_text)
        if payload is None:
            return LLMAnalysisResult(
                enabled=True,
                success=False,
                error_message="LLM output could not be parsed as JSON.",
                raw_output_preview=client_result.output_text[:1000],
            )

        return LLMAnalysisResult(
            enabled=True,
            success=True,
            summary=payload.get("summary"),
            task_type=payload.get("task_type"),
            task_type_reason=payload.get("task_type_reason"),
            possible_root_causes=payload.get("possible_root_causes", []),
            suggested_solution_plan=payload.get("suggested_solution_plan", []),
            affected_modules=payload.get("affected_modules", []),
            required_resources=payload.get("required_resources", []),
            risks=payload.get("risks", []),
            uncertainties=payload.get("uncertainties", []),
            need_human_confirmation=payload.get("need_human_confirmation", True),
            raw_output_preview=client_result.output_text[:1000],
        )
