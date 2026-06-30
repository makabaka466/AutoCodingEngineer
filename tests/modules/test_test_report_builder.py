import json
from pathlib import Path

from app.core.models.test_models import (
    ProjectType,
    TestCommand,
    TestCommandResult,
    TestPlan,
    TestRunResult,
)
from app.modules.test_report_builder.service import TestReportBuilderService


def test_test_report_builder_writes_markdown_and_json(tmp_path: Path):
    service = TestReportBuilderService(output_root=tmp_path / "outputs")
    test_plan = TestPlan(
        project_types=[ProjectType(language="python", framework="pytest", confidence=0.95)],
        commands=[
            TestCommand(
                name="pytest",
                command=["python", "-m", "pytest", "-v"],
                cwd=str(tmp_path),
                reason="Detected pytest project",
            )
        ],
    )
    test_run_result = TestRunResult(
        passed=True,
        total_commands=1,
        passed_commands=1,
        failed_commands=0,
        results=[
            TestCommandResult(
                name="pytest",
                command=["python", "-m", "pytest", "-v"],
                cwd=str(tmp_path),
                exit_code=0,
                passed=True,
                duration_seconds=1.23,
                stdout_path=str(tmp_path / "stdout.log"),
                stderr_path=str(tmp_path / "stderr.log"),
                log_index_path=str(tmp_path / "index.json"),
                stdout_preview="1 passed",
            )
        ],
    )

    report_paths = service.build(
        project_path=tmp_path,
        test_plan=test_plan,
        test_run_result=test_run_result,
    )

    assert Path(report_paths.report_markdown_path).exists()
    assert Path(report_paths.report_json_path).exists()
    payload = json.loads(Path(report_paths.report_json_path).read_text(encoding="utf-8"))
    assert payload["test_run_result"]["passed"] is True
    assert payload["ci_summary"]["passed"] is True
    assert payload["ci_summary"]["log_index_path"] == str(tmp_path / "index.json")
