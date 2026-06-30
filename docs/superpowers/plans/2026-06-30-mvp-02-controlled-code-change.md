# MVP-02 Controlled Code Change Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add a controlled code change workflow that can generate change plans, preview patch operations in dry-run mode, safely apply bounded patches after explicit confirmation, and produce diff/report artifacts.

**Architecture:** Keep the existing analysis pipeline intact and build a parallel change pipeline on top of it. The new flow will load or generate analysis results, derive a bounded `ChangePlan`, create a `PatchPlan`, guard file paths and diff scope, optionally apply patch operations with backups, and emit a change report.

**Tech Stack:** Python 3.12+, Typer, Pydantic v2, pydantic-settings, pytest, ruff, PyYAML

---

## File Structure

- Modify: `E:\learning\project\AutoCodingEngineer\app\cli.py`
- Modify: `E:\learning\project\AutoCodingEngineer\app\config.py`
- Modify: `E:\learning\project\AutoCodingEngineer\app\core\models\report.py`
- Modify: `E:\learning\project\AutoCodingEngineer\README.md`
- Create: `E:\learning\project\AutoCodingEngineer\app\core\models\change_models.py`
- Create: `E:\learning\project\AutoCodingEngineer\app\modules\change_planner\__init__.py`
- Create: `E:\learning\project\AutoCodingEngineer\app\modules\change_planner\service.py`
- Create: `E:\learning\project\AutoCodingEngineer\app\modules\patch_generator\__init__.py`
- Create: `E:\learning\project\AutoCodingEngineer\app\modules\patch_generator\service.py`
- Create: `E:\learning\project\AutoCodingEngineer\app\modules\patch_applier\__init__.py`
- Create: `E:\learning\project\AutoCodingEngineer\app\modules\patch_applier\service.py`
- Create: `E:\learning\project\AutoCodingEngineer\app\modules\diff_guard\__init__.py`
- Create: `E:\learning\project\AutoCodingEngineer\app\modules\diff_guard\service.py`
- Create: `E:\learning\project\AutoCodingEngineer\app\modules\change_report_builder\__init__.py`
- Create: `E:\learning\project\AutoCodingEngineer\app\modules\change_report_builder\service.py`
- Create: `E:\learning\project\AutoCodingEngineer\app\pipelines\change_pipeline.py`
- Create: `E:\learning\project\AutoCodingEngineer\app\tools\diff_tool.py`
- Create: `E:\learning\project\AutoCodingEngineer\app\tools\backup_tool.py`
- Create: `E:\learning\project\AutoCodingEngineer\app\tools\path_guard.py`
- Create: `E:\learning\project\AutoCodingEngineer\app\tools\analysis_result_loader.py`
- Create: `E:\learning\project\AutoCodingEngineer\tests\modules\test_change_planner.py`
- Create: `E:\learning\project\AutoCodingEngineer\tests\modules\test_patch_generator.py`
- Create: `E:\learning\project\AutoCodingEngineer\tests\modules\test_patch_applier.py`
- Create: `E:\learning\project\AutoCodingEngineer\tests\modules\test_diff_guard.py`
- Create: `E:\learning\project\AutoCodingEngineer\tests\modules\test_path_guard.py`
- Create: `E:\learning\project\AutoCodingEngineer\tests\pipelines\test_change_pipeline.py`

### Task 1: Define failing tests for guarded change planning

**Files:**
- Create: `tests/modules/test_change_planner.py`
- Create: `tests/modules/test_path_guard.py`

- [ ] Add a failing test proving `ChangePlan` can be generated from analysis results.
- [ ] Add a failing test proving forbidden or protected files become `can_modify = false`.
- [ ] Add a failing test proving path traversal or `.git` targets are blocked.
- [ ] Run: `python -m pytest tests/modules/test_change_planner.py tests/modules/test_path_guard.py -v`
- [ ] Confirm failures are caused by missing models/services rather than malformed tests.

### Task 2: Implement change models, path guard, and change planner

**Files:**
- Create: `app/core/models/change_models.py`
- Create: `app/tools/path_guard.py`
- Create: `app/modules/change_planner/service.py`

- [ ] Add `ChangePlan`, `CandidateChangeFile`, `PatchOperation`, `PatchPlan`, `PatchApplyResult`, and `DiffGuardResult`.
- [ ] Implement project-root path validation and forbidden-directory blocking.
- [ ] Implement change plan generation from analysis results, scope control, and ranked files.
- [ ] Re-run Task 1 tests until green.

### Task 3: Add patch generation and patch application with dry-run first

**Files:**
- Create: `tests/modules/test_patch_generator.py`
- Create: `tests/modules/test_patch_applier.py`
- Create: `app/modules/patch_generator/service.py`
- Create: `app/modules/patch_applier/service.py`
- Create: `app/tools/backup_tool.py`

- [ ] Add failing tests for dry-run not writing files.
- [ ] Add failing tests for `replace` with unique match, zero matches, and multiple matches.
- [ ] Add failing tests for backup creation before apply.
- [ ] Implement a safe rule-based patch generator for low-risk operations such as appending change-plan docs and bounded replace operations.
- [ ] Implement patch application with backup creation, replace uniqueness enforcement, and explicit apply gating.
- [ ] Re-run patch tests until green.

### Task 4: Add diff tooling, diff guard, and change reports

**Files:**
- Create: `tests/modules/test_diff_guard.py`
- Create: `app/tools/diff_tool.py`
- Create: `app/modules/diff_guard/service.py`
- Create: `app/modules/change_report_builder/service.py`

- [ ] Add failing tests for non-candidate file detection, protected file detection, and dangerous keyword detection.
- [ ] Implement diff summary collection and diff line counting.
- [ ] Implement diff guard checks for scope, protected files, forbidden patterns, and dangerous keywords.
- [ ] Implement Markdown and JSON change reports with backup and guard output.
- [ ] Re-run diff/report tests until green.

### Task 5: Add change pipeline and CLI modes

**Files:**
- Create: `tests/pipelines/test_change_pipeline.py`
- Modify: `tests/modules/test_cli.py`
- Create: `app/tools/analysis_result_loader.py`
- Create: `app/pipelines/change_pipeline.py`
- Modify: `app/cli.py`
- Modify: `app/config.py`
- Modify: `app/core/models/report.py`

- [ ] Add failing tests for `--mode analyze`, `--mode plan-change`, and `--mode apply-change`.
- [ ] Add failing tests ensuring `--apply` is required for file writes.
- [ ] Add failing tests for loading prior analysis JSON.
- [ ] Implement the change pipeline that can reuse `analysis_pipeline` or load JSON.
- [ ] Extend the CLI while keeping the old invocation working.
- [ ] Re-run pipeline and CLI tests until green.

### Task 6: Final verification and docs

**Files:**
- Modify: `README.md`

- [ ] Document analyze / plan-change / apply-change usage examples.
- [ ] Run: `python -m pytest -v`
- [ ] Run: `python -m ruff check .`
- [ ] Smoke test: `python -m app.cli --project-path "E:\learning\project\AutoCodingEngineer\tests\fixtures\sample_repo" --task "修复上传接口中 IOT 表成功但 testMod 表缺失的问题" --mode plan-change --dry-run`
- [ ] Smoke test: `python -m app.cli --project-path "E:\learning\project\AutoCodingEngineer\tests\fixtures\sample_repo" --analysis-json "outputs/json/task-analysis-20260630-100808.json" --mode apply-change`
- [ ] Confirm no file write occurs without `--apply`, and confirm change reports are emitted.
