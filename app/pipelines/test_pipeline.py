"""Standalone test verification pipeline."""

from pathlib import Path

from app.modules.project_detector.service import ProjectDetectorService
from app.modules.test_planner.service import TestPlannerService
from app.modules.test_report_builder.service import TestReportBuilderService
from app.modules.test_runner.service import TestRunnerService


class TestPipeline:
    """Detect, plan, run, and report test verification."""

    __test__ = False

    def __init__(self) -> None:
        self.project_detector = ProjectDetectorService()
        self.test_planner = TestPlannerService()
        self.test_report_builder = TestReportBuilderService()

    def run(
        self,
        project_path: Path,
        manual_commands: list[list[str]] | None = None,
        timeout_seconds: int = 120,
    ):
        detection_result = self.project_detector.detect(project_path)
        test_plan = self.test_planner.build(
            project_path=project_path,
            project_types=detection_result.project_types,
            manual_commands=manual_commands,
            timeout_seconds=timeout_seconds,
        )
        test_plan.warnings.extend(detection_result.warnings)
        test_plan.uncertainties.extend(detection_result.uncertainties)

        test_run_result = TestRunnerService(project_path=project_path).run(test_plan)
        return self.test_report_builder.build(
            project_path=project_path,
            test_plan=test_plan,
            test_run_result=test_run_result,
        )
