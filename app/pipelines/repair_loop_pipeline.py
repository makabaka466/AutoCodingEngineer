"""Standalone repair-loop pipeline."""

from pathlib import Path

from app.core.models.change_models import CandidateChangeFile
from app.core.models.repair_models import FailureContext, RepairLoopResult, RepairRoundResult
from app.modules.failure_analyzer.service import FailureAnalyzerService
from app.modules.repair_planner.service import RepairPlannerService
from app.modules.repair_report_builder.service import RepairReportBuilderService
from app.tools.report_loader import ReportLoader


class RepairLoopPipeline:
    """Analyze failed verification reports and build bounded repair-loop results."""

    __test__ = False

    def __init__(self) -> None:
        self.report_loader = ReportLoader()
        self.failure_analyzer = FailureAnalyzerService()
        self.repair_planner = RepairPlannerService()
        self.report_builder = RepairReportBuilderService()

    def run(
        self,
        project_path: Path,
        test_report_path: Path,
        change_report_path: Path | None = None,
        analysis_report_path: Path | None = None,
        max_rounds: int = 1,
        repair_dry_run: bool = True,
        llm_enabled: bool = False,
    ) -> RepairLoopResult:
        test_report = self.report_loader.load_test_report(test_report_path)
        change_report = (
            self.report_loader.load_change_report(change_report_path)
            if change_report_path is not None
            else None
        )
        analysis_report = (
            self.report_loader.load_analysis_report(analysis_report_path)
            if analysis_report_path is not None
            else None
        )

        context = self._build_failure_context(
            project_path=project_path,
            test_report_path=test_report_path,
            test_payload=test_report.payload or {},
            change_report_path=change_report_path,
            change_payload=(change_report.payload if change_report is not None else None) or {},
            analysis_report_path=analysis_report_path,
            analysis_payload=(
                analysis_report.payload if analysis_report is not None else None
            )
            or {},
        )
        failure_analysis = self.failure_analyzer.analyze(context, llm_enabled=llm_enabled)
        candidate_files = [
            CandidateChangeFile(
                path=item,
                reason="Derived from change report for repair loop.",
                score=0.8,
                can_modify=True,
            )
            for item in context.changed_files
        ]
        repair_plan = self.repair_planner.build(
            round_no=1,
            failure_analysis=failure_analysis,
            candidate_files=candidate_files,
            max_rounds=max_rounds,
        )

        final_status = "blocked"
        stopped_reason = "automatic repair blocked"
        if not repair_plan.blocked and repair_dry_run:
            final_status = "manual_required"
            stopped_reason = "repair dry-run only"

        round_result = RepairRoundResult(
            round_no=1,
            failure_analysis=failure_analysis,
            repair_plan=repair_plan,
            patch_applied=False,
            change_report_path=str(change_report_path) if change_report_path else None,
            test_report_path=str(test_report_path),
            tests_passed=False,
            stopped_reason=stopped_reason,
            warnings=list(context.uncertainties),
        )
        result = RepairLoopResult(
            task_description=context.task_description,
            project_path=str(project_path),
            max_rounds=max_rounds,
            total_rounds=1,
            final_status=final_status,
            rounds=[round_result],
            final_summary=stopped_reason,
        )
        report_paths = self.report_builder.build(result)
        result.report_markdown_path = str(report_paths.markdown_path)
        result.report_json_path = str(report_paths.json_path)
        return result

    def _build_failure_context(
        self,
        project_path: Path,
        test_report_path: Path,
        test_payload: dict,
        change_report_path: Path | None,
        change_payload: dict,
        analysis_report_path: Path | None,
        analysis_payload: dict,
    ) -> FailureContext:
        results = test_payload.get("test_run_result", {}).get("results", [])
        failed_results = [item for item in results if not item.get("passed", False)]
        first_failed = failed_results[0] if failed_results else {}
        task_payload = change_payload.get("task", {}) or analysis_payload.get("task", {})
        return FailureContext(
            task_description=task_payload.get("description"),
            project_path=str(project_path),
            analysis_report_path=str(analysis_report_path) if analysis_report_path else None,
            change_report_path=str(change_report_path) if change_report_path else None,
            test_report_path=str(test_report_path),
            log_index_path=first_failed.get("log_index_path"),
            failed_commands=[" ".join(item.get("command", [])) for item in failed_results],
            failure_categories=[
                item.get("failure_category")
                for item in failed_results
                if item.get("failure_category") is not None
            ],
            stdout_preview=first_failed.get("stdout_preview"),
            stderr_preview=first_failed.get("stderr_preview"),
            changed_files=change_payload.get("changed_files", []),
            diff_summary=change_payload.get("diff_summary"),
            uncertainties=[],
        )
