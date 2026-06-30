# MVP-04 Failure Analysis And Repair Loop Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a low-coupling repair-loop workflow that analyzes failed verification runs, decides whether a safe automatic repair is allowed, and produces structured repair reports.

**Architecture:** Add a standalone `RepairLoopPipeline` that consumes existing analysis, change, and test reports through a small report-loader utility. Keep failure analysis, repair planning, reporting, and CLI integration in separate modules so `ChangePipeline` remains a thin caller when `--repair-on-fail` is enabled.

**Tech Stack:** Python 3.12, Pydantic, Typer, pytest, Ruff, existing patch/test/diff guard modules, optional local Ollama client

---

### Task 1: Repair Models And Report Loader

**Files:**
- Create: `app/core/models/repair_models.py`
- Create: `app/tools/report_loader.py`
- Test: `tests/tools/test_report_loader.py`

- [ ] **Step 1: Write the failing tests**

```python
from pathlib import Path

from app.tools.report_loader import ReportLoader


def test_report_loader_reads_test_report(tmp_path: Path):
    report_path = tmp_path / "test-report.json"
    report_path.write_text('{"test_run_result":{"passed":false}}', encoding="utf-8")

    result = ReportLoader().load_test_report(report_path)

    assert result.success is True
    assert result.payload["test_run_result"]["passed"] is False


def test_report_loader_returns_structured_error_for_missing_file(tmp_path: Path):
    result = ReportLoader().load_change_report(tmp_path / "missing.json")

    assert result.success is False
    assert "does not exist" in result.error_message
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `D:\python312\python.exe -m pytest tests/tools/test_report_loader.py -v`
Expected: FAIL because `app.tools.report_loader` does not exist yet

- [ ] **Step 3: Write minimal implementation**

```python
class ReportLoaderResult(BaseModel):
    success: bool
    payload: dict | None = None
    error_message: str | None = None


class ReportLoader:
    def load_test_report(self, path: Path) -> ReportLoaderResult:
        ...
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `D:\python312\python.exe -m pytest tests/tools/test_report_loader.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add app/core/models/repair_models.py app/tools/report_loader.py tests/tools/test_report_loader.py
git commit -m "feat: add repair models and report loader"
```

### Task 2: Rule-Based Failure Analyzer

**Files:**
- Create: `app/modules/failure_analyzer/__init__.py`
- Create: `app/modules/failure_analyzer/prompt.py`
- Create: `app/modules/failure_analyzer/service.py`
- Test: `tests/modules/test_failure_analyzer.py`

- [ ] **Step 1: Write the failing tests**

```python
from app.core.models.repair_models import FailureContext
from app.modules.failure_analyzer.service import FailureAnalyzerService


def test_failure_analyzer_blocks_guard_blocked_repairs():
    context = FailureContext(
        project_path="demo",
        failed_commands=["python -m pytest -v"],
        failure_categories=["guard_blocked"],
    )

    result = FailureAnalyzerService().analyze(context)

    assert result.can_auto_repair is False
    assert "command guard" in " ".join(result.auto_repair_block_reasons).lower()


def test_failure_analyzer_allows_low_risk_lint_repairs():
    context = FailureContext(
        project_path="demo",
        failed_commands=["python -m ruff check ."],
        failure_categories=["lint_failed"],
        changed_files=["app/demo.py"],
        stderr_preview="F401 imported but unused",
    )

    result = FailureAnalyzerService().analyze(context)

    assert result.can_auto_repair is True
    assert result.is_related_to_current_change is True
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `D:\python312\python.exe -m pytest tests/modules/test_failure_analyzer.py -v`
Expected: FAIL because the failure analyzer module does not exist yet

- [ ] **Step 3: Write minimal implementation**

```python
class FailureAnalyzerService:
    def analyze(self, context: FailureContext, llm_enabled: bool = False) -> FailureAnalysis:
        ...
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `D:\python312\python.exe -m pytest tests/modules/test_failure_analyzer.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add app/modules/failure_analyzer tests/modules/test_failure_analyzer.py
git commit -m "feat: add rule-based failure analyzer"
```

### Task 3: Optional LLM Failure Analysis Merge

**Files:**
- Modify: `app/modules/failure_analyzer/service.py`
- Test: `tests/modules/test_failure_analyzer.py`

- [ ] **Step 1: Write the failing tests**

```python
def test_failure_analyzer_falls_back_when_llm_response_is_invalid():
    class FakeClient:
        def generate(self, prompt: str):
            class Result:
                success = True
                output_text = "not-json"
                error_message = None
            return Result()

    context = FailureContext(project_path="demo", failure_categories=["test_failed"])

    result = FailureAnalyzerService(client=FakeClient()).analyze(context, llm_enabled=True)

    assert result.llm_used is False
    assert result.llm_error_message
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `D:\python312\python.exe -m pytest tests/modules/test_failure_analyzer.py -v`
Expected: FAIL because fallback metadata is not implemented yet

- [ ] **Step 3: Write minimal implementation**

```python
if llm_enabled:
    llm_result = self._analyze_with_llm(context, base_result)
    if llm_result.success:
        ...
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `D:\python312\python.exe -m pytest tests/modules/test_failure_analyzer.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add app/modules/failure_analyzer/service.py tests/modules/test_failure_analyzer.py
git commit -m "feat: add optional llm failure analysis"
```

### Task 4: Repair Planner

**Files:**
- Create: `app/modules/repair_planner/__init__.py`
- Create: `app/modules/repair_planner/service.py`
- Test: `tests/modules/test_repair_planner.py`

- [ ] **Step 1: Write the failing tests**

```python
from app.core.models.repair_models import FailureAnalysis
from app.modules.repair_planner.service import RepairPlannerService


def test_repair_planner_blocks_when_auto_repair_is_not_allowed():
    analysis = FailureAnalysis(
        summary="blocked",
        failure_categories=["timeout"],
        can_auto_repair=False,
        auto_repair_block_reasons=["timeout requires manual investigation"],
    )

    result = RepairPlannerService().build(round_no=1, failure_analysis=analysis)

    assert result.blocked is True
    assert result.should_apply_patch is False


def test_repair_planner_generates_low_risk_lint_repair_plan():
    analysis = FailureAnalysis(
        summary="lint issue",
        failure_categories=["lint_failed"],
        can_auto_repair=True,
        related_files=["app/demo.py"],
        confidence=0.9,
        need_human_confirmation=False,
    )

    result = RepairPlannerService().build(round_no=1, failure_analysis=analysis)

    assert result.blocked is False
    assert result.should_apply_patch is True
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `D:\python312\python.exe -m pytest tests/modules/test_repair_planner.py -v`
Expected: FAIL because `RepairPlannerService` does not exist yet

- [ ] **Step 3: Write minimal implementation**

```python
class RepairPlannerService:
    def build(self, round_no: int, failure_analysis: FailureAnalysis) -> RepairPlan:
        ...
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `D:\python312\python.exe -m pytest tests/modules/test_repair_planner.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add app/modules/repair_planner tests/modules/test_repair_planner.py
git commit -m "feat: add repair planner"
```

### Task 5: Repair Report Builder

**Files:**
- Create: `app/modules/repair_report_builder/__init__.py`
- Create: `app/modules/repair_report_builder/service.py`
- Test: `tests/modules/test_repair_report_builder.py`

- [ ] **Step 1: Write the failing tests**

```python
def test_repair_report_builder_writes_markdown_and_json(...):
    ...
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `D:\python312\python.exe -m pytest tests/modules/test_repair_report_builder.py -v`
Expected: FAIL because the report builder module does not exist yet

- [ ] **Step 3: Write minimal implementation**

```python
class RepairReportBuilderService:
    def build(self, result: RepairLoopResult) -> ReportPaths:
        ...
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `D:\python312\python.exe -m pytest tests/modules/test_repair_report_builder.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add app/modules/repair_report_builder tests/modules/test_repair_report_builder.py
git commit -m "feat: add repair loop report builder"
```

### Task 6: Repair Loop Pipeline Dry-Run

**Files:**
- Create: `app/pipelines/repair_loop_pipeline.py`
- Test: `tests/pipelines/test_repair_loop_pipeline.py`

- [ ] **Step 1: Write the failing tests**

```python
def test_repair_loop_pipeline_blocks_and_reports_without_writing_files(...):
    ...
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `D:\python312\python.exe -m pytest tests/pipelines/test_repair_loop_pipeline.py -v`
Expected: FAIL because the pipeline does not exist yet

- [ ] **Step 3: Write minimal implementation**

```python
class RepairLoopPipeline:
    def run(...):
        ...
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `D:\python312\python.exe -m pytest tests/pipelines/test_repair_loop_pipeline.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add app/pipelines/repair_loop_pipeline.py tests/pipelines/test_repair_loop_pipeline.py
git commit -m "feat: add repair loop pipeline"
```

### Task 7: CLI And Change Pipeline Integration

**Files:**
- Modify: `app/cli.py`
- Modify: `app/pipelines/change_pipeline.py`
- Test: `tests/modules/test_cli_repair_modes.py`
- Test: `tests/pipelines/test_change_pipeline.py`

- [ ] **Step 1: Write the failing tests**

```python
def test_cli_mode_repair_loop_runs_from_existing_reports():
    ...


def test_change_pipeline_can_trigger_repair_loop_on_failed_tests():
    ...
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `D:\python312\python.exe -m pytest tests/modules/test_cli_repair_modes.py tests/pipelines/test_change_pipeline.py -v`
Expected: FAIL because the new CLI options and integration path are missing

- [ ] **Step 3: Write minimal implementation**

```python
if mode == "repair-loop":
    ...
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `D:\python312\python.exe -m pytest tests/modules/test_cli_repair_modes.py tests/pipelines/test_change_pipeline.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add app/cli.py app/pipelines/change_pipeline.py tests/modules/test_cli_repair_modes.py tests/pipelines/test_change_pipeline.py
git commit -m "feat: integrate repair loop into cli and change pipeline"
```

### Task 8: Documentation And Full Verification

**Files:**
- Modify: `README.md`
- Create: `docs/examples/repair-loop-scenarios.md`

- [ ] **Step 1: Add usage documentation**

```markdown
## Repair Loop

Use `--mode repair-loop` to analyze a failed verification run from existing report files.
```

- [ ] **Step 2: Run focused verification**

Run: `D:\python312\python.exe -m pytest tests/tools/test_report_loader.py tests/modules/test_failure_analyzer.py tests/modules/test_repair_planner.py tests/modules/test_repair_report_builder.py tests/pipelines/test_repair_loop_pipeline.py tests/modules/test_cli_repair_modes.py -v`
Expected: PASS

- [ ] **Step 3: Run full verification**

Run: `D:\python312\python.exe -m pytest -v`
Expected: PASS

- [ ] **Step 4: Run lint verification**

Run: `D:\python312\python.exe -m ruff check .`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add README.md docs/examples/repair-loop-scenarios.md
git commit -m "docs: add repair loop usage examples"
```
