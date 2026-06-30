"""Execute planned test commands and aggregate results."""

from pathlib import Path

from app.core.models.test_models import TestPlan, TestRunResult
from app.tools.process_runner import ProcessRunner


class TestRunnerService:
    """Run a test plan using the safe process runner."""

    __test__ = False

    def __init__(self, project_path: Path) -> None:
        self.project_path = project_path.resolve()
        self.process_runner = ProcessRunner(self.project_path)

    def run(self, test_plan: TestPlan) -> TestRunResult:
        results = []
        warnings: list[str] = []
        errors: list[str] = []

        for command in test_plan.commands:
            result = self.process_runner.run(command)
            results.append(result)
            if not result.passed:
                message = (
                    result.error_message
                    or f"{command.name} failed with exit code {result.exit_code}"
                )
                if command.required:
                    errors.append(message)
                else:
                    warnings.append(message)

        passed_commands = sum(1 for item in results if item.passed)
        failed_commands = len(results) - passed_commands
        passed = not errors

        return TestRunResult(
            passed=passed,
            total_commands=len(results),
            passed_commands=passed_commands,
            failed_commands=failed_commands,
            results=results,
            warnings=warnings,
            errors=errors,
        )
