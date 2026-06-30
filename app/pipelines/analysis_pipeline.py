"""Main analysis pipeline."""

from pathlib import Path

from app.config import get_settings
from app.core.models.report import PipelineResult
from app.modules.analysis_merger.service import AnalysisMergerService
from app.modules.file_ranker.service import FileRankerService
from app.modules.llm_task_analyzer.service import LLMTaskAnalyzerService
from app.modules.repo_scanner.service import RepoScannerService
from app.modules.report_builder.service import ReportBuilderService
from app.modules.scope_analyzer.service import ScopeAnalyzerService
from app.modules.task_analyzer.service import TaskAnalyzerService
from app.modules.task_intake.service import TaskIntakeService


class AnalysisPipeline:
    """Orchestrate the full analysis flow."""

    def __init__(self) -> None:
        settings = get_settings()
        self.settings = settings
        self.task_intake = TaskIntakeService()
        self.repo_scanner = RepoScannerService()
        self.file_ranker = FileRankerService()
        self.task_analyzer = TaskAnalyzerService()
        self.llm_task_analyzer = LLMTaskAnalyzerService()
        self.analysis_merger = AnalysisMergerService()
        self.scope_analyzer = ScopeAnalyzerService()
        self.report_builder = ReportBuilderService(output_root=settings.output_dir)

    def run(
        self,
        description: str,
        project_path: Path,
        llm_enabled: bool | None = None,
    ) -> PipelineResult:
        task = self.task_intake.build_task(description=description, project_path=project_path)
        summary = self.repo_scanner.scan(task.project_path)
        ranked_files = self.file_ranker.rank(
            task,
            summary,
            top_k=self.settings.top_k,
            include_snippets=self.settings.include_snippets,
        )
        analysis = self.task_analyzer.analyze(task, ranked_files)
        enabled = self.settings.llm_enabled if llm_enabled is None else llm_enabled
        if enabled:
            llm_analysis = self.llm_task_analyzer.analyze(task, analysis, summary)
            analysis = self.analysis_merger.merge(analysis, llm_analysis)
            analysis.llm_analysis = llm_analysis
        else:
            analysis.llm_analysis = None
        scope_control = self.scope_analyzer.analyze(task, analysis, ranked_files)
        report_paths = self.report_builder.build(task, summary, analysis, scope_control)
        return PipelineResult(
            task=task,
            project_summary=summary,
            analysis=analysis,
            scope_control=scope_control,
            report_paths=report_paths,
        )
