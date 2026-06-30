# MVP-03 Test Verification Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add a safe, traceable automated test verification workflow that can run independently or immediately after controlled code changes.

**Architecture:** Keep the existing modular monolith and add a parallel `test_pipeline` that detects project type, generates a bounded test plan, validates commands against a whitelist, executes them without shell expansion, and writes verification reports. The existing `change_pipeline` remains intact and optionally invokes the new test pipeline after successful patch apply and diff guard checks.

**Tech Stack:** Python 3.12+, Typer, Pydantic v2, pydantic-settings, pytest, ruff, subprocess

---

## File Structure

- Create: `E:\learning\project\AutoCodingEngineer\app\core\models\test_models.py`
- Create: `E:\learning\project\AutoCodingEngineer\app\modules\project_detector\__init__.py`
- Create: `E:\learning\project\AutoCodingEngineer\app\modules\project_detector\service.py`
- Create: `E:\learning\project\AutoCodingEngineer\app\modules\test_planner\__init__.py`
- Create: `E:\learning\project\AutoCodingEngineer\app\modules\test_planner\service.py`
- Create: `E:\learning\project\AutoCodingEngineer\app\modules\test_runner\__init__.py`
- Create: `E:\learning\project\AutoCodingEngineer\app\modules\test_runner\service.py`
- Create: `E:\learning\project\AutoCodingEngineer\app\modules\test_report_builder\__init__.py`
- Create: `E:\learning\project\AutoCodingEngineer\app\modules\test_report_builder\service.py`
- Create: `E:\learning\project\AutoCodingEngineer\app\pipelines\test_pipeline.py`
- Create: `E:\learning\project\AutoCodingEngineer\app\tools\command_guard.py`
- Create: `E:\learning\project\AutoCodingEngineer\app\tools\process_runner.py`
- Modify: `E:\learning\project\AutoCodingEngineer\app\cli.py`
- Modify: `E:\learning\project\AutoCodingEngineer\app\pipelines\change_pipeline.py`
- Modify: `E:\learning\project\AutoCodingEngineer\app\modules\change_report_builder\service.py`
- Modify: `E:\learning\project\AutoCodingEngineer\app\core\models\report.py`
- Modify: `E:\learning\project\AutoCodingEngineer\README.md`
- Create: `E:\learning\project\AutoCodingEngineer\tests\modules\test_project_detector.py`
- Create: `E:\learning\project\AutoCodingEngineer\tests\modules\test_test_planner.py`
- Create: `E:\learning\project\AutoCodingEngineer\tests\modules\test_command_guard.py`
- Create: `E:\learning\project\AutoCodingEngineer\tests\modules\test_process_runner.py`
- Create: `E:\learning\project\AutoCodingEngineer\tests\modules\test_test_runner.py`
- Create: `E:\learning\project\AutoCodingEngineer\tests\modules\test_test_report_builder.py`
- Create: `E:\learning\project\AutoCodingEngineer\tests\pipelines\test_test_pipeline.py`
- Modify: `E:\learning\project\AutoCodingEngineer\tests\modules\test_cli.py`
- Create: `E:\learning\project\AutoCodingEngineer\tests\modules\test_cli_test_modes.py`

### Task 1: Define test verification models and project detection

**Files:**
- Create: `app/core/models/test_models.py`
- Create: `app/modules/project_detector/__init__.py`
- Create: `app/modules/project_detector/service.py`
- Create: `tests/modules/test_project_detector.py`

- [ ] Add failing tests for Python, .NET, Node, and SQL project detection plus uncertain detection.
- [ ] Run: `python -m pytest tests/modules/test_project_detector.py -v`
- [ ] Implement `ProjectType`, `TestCommand`, `TestPlan`, `TestCommandResult`, `TestRunResult`, and `TestPipelineResult`.
- [ ] Implement project detection heuristics using file-system evidence only.
- [ ] Re-run `python -m pytest tests/modules/test_project_detector.py -v` until green.

### Task 2: Add command whitelist validation

**Files:**
- Create: `app/tools/command_guard.py`
- Create: `tests/modules/test_command_guard.py`

- [ ] Add failing tests for allowed commands: `python -m pytest -v`, `python -m ruff check .`, `dotnet build`, `dotnet test`, `npm test`, `npm run lint`, `npm run typecheck`.
- [ ] Add failing tests for blocked commands: `rm -rf`, `Remove-Item -Recurse`, `DROP TABLE`, `npm publish`, `dotnet publish`, chained commands, piped commands, redirected commands, and string shell commands.
- [ ] Run: `python -m pytest tests/modules/test_command_guard.py -v`
- [ ] Implement `CommandGuardResult` plus path, token, and shell-safety validation.
- [ ] Re-run `python -m pytest tests/modules/test_command_guard.py -v` until green.

### Task 3: Plan tests from detected project types

**Files:**
- Create: `app/modules/test_planner/__init__.py`
- Create: `app/modules/test_planner/service.py`
- Create: `tests/modules/test_test_planner.py`

- [ ] Add failing tests for Python pytest and ruff planning, .NET build/test planning, Node script planning, SQL warning-only planning, and manual test command validation.
- [ ] Run: `python -m pytest tests/modules/test_test_planner.py -v`
- [ ] Implement `TestPlannerService` so it produces only whitelisted commands and records warnings or uncertainties when planning is partial.
- [ ] Re-run `python -m pytest tests/modules/test_test_planner.py -v` until green.

### Task 4: Execute commands safely and aggregate run results

**Files:**
- Create: `app/tools/process_runner.py`
- Create: `app/modules/test_runner/__init__.py`
- Create: `app/modules/test_runner/service.py`
- Create: `tests/modules/test_process_runner.py`
- Create: `tests/modules/test_test_runner.py`

- [ ] Add failing tests for stdout/stderr capture, exit code reporting, timeout handling, log persistence, required command failure, and optional command warning behavior.
- [ ] Run: `python -m pytest tests/modules/test_process_runner.py tests/modules/test_test_runner.py -v`
- [ ] Implement `ProcessRunner` using `subprocess.run(..., shell=False)` with timeout and bounded previews.
- [ ] Implement `TestRunnerService` to validate commands via `CommandGuard` before execution and aggregate `TestRunResult`.
- [ ] Re-run `python -m pytest tests/modules/test_process_runner.py tests/modules/test_test_runner.py -v` until green.

### Task 5: Build standalone test reports and pipeline

**Files:**
- Create: `app/modules/test_report_builder/__init__.py`
- Create: `app/modules/test_report_builder/service.py`
- Create: `app/pipelines/test_pipeline.py`
- Create: `tests/modules/test_test_report_builder.py`
- Create: `tests/pipelines/test_test_pipeline.py`

- [ ] Add failing tests for Markdown and JSON report generation and end-to-end test pipeline execution.
- [ ] Run: `python -m pytest tests/modules/test_test_report_builder.py tests/pipelines/test_test_pipeline.py -v`
- [ ] Implement test report writing to `outputs/reports`, `outputs/json`, and `outputs/test-logs`.
- [ ] Implement `TestPipeline` to compose detector, planner, runner, and report builder.
- [ ] Re-run `python -m pytest tests/modules/test_test_report_builder.py tests/pipelines/test_test_pipeline.py -v` until green.

### Task 6: Integrate test mode into CLI and controlled change flow

**Files:**
- Modify: `app/cli.py`
- Modify: `app/pipelines/change_pipeline.py`
- Modify: `app/modules/change_report_builder/service.py`
- Modify: `app/core/models/report.py`
- Modify: `tests/modules/test_cli.py`
- Create: `tests/modules/test_cli_test_modes.py`

- [ ] Add failing tests for `--mode test`, `--run-tests`, `--skip-tests`, `--test-timeout`, and `--test-command`.
- [ ] Add failing tests proving `apply-change --apply --run-tests` triggers the test pipeline and records report paths.
- [ ] Run: `python -m pytest tests/modules/test_cli.py tests/modules/test_cli_test_modes.py tests/pipelines/test_change_pipeline.py -v`
- [ ] Extend CLI to support standalone test verification and controlled-change post-apply test execution.
- [ ] Extend change reporting to include test report paths, pass/fail summary, and follow-up guidance.
- [ ] Re-run `python -m pytest tests/modules/test_cli.py tests/modules/test_cli_test_modes.py tests/pipelines/test_change_pipeline.py -v` until green.

### Task 7: Documentation and final verification

**Files:**
- Modify: `README.md`

- [ ] Document new test-verification modes, flags, whitelist behavior, and example flows.
- [ ] Run: `python -m pytest -v`
- [ ] Run: `python -m ruff check .`
- [ ] Smoke test: `python -m app.cli --project-path "E:\learning\project\AutoCodingEngineer" --mode test`
- [ ] Confirm test and change reports include report paths, summaries, warnings, and preserved logs.
