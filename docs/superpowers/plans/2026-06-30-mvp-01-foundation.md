# MVP-01 Foundation Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build the first runnable CLI foundation for the automated task analysis system, including project scaffolding, structured models, core analysis flow, and report output.

**Architecture:** This implementation uses a modular monolith. The CLI calls a single analysis pipeline, which orchestrates focused modules for task intake, repository scanning, file ranking, task analysis, scope analysis, and report building. External concerns such as filesystem access and future LLM integration stay behind dedicated tool modules.

**Tech Stack:** Python 3.12+, Typer, Pydantic v2, pydantic-settings, pytest, ruff

---

## File Structure

- Create: `E:\learning\project\AutoCodingEngineer\pyproject.toml`
- Create: `E:\learning\project\AutoCodingEngineer\README.md`
- Create: `E:\learning\project\AutoCodingEngineer\.env.example`
- Create: `E:\learning\project\AutoCodingEngineer\app\__init__.py`
- Create: `E:\learning\project\AutoCodingEngineer\app\main.py`
- Create: `E:\learning\project\AutoCodingEngineer\app\cli.py`
- Create: `E:\learning\project\AutoCodingEngineer\app\config.py`
- Create: `E:\learning\project\AutoCodingEngineer\app\core\__init__.py`
- Create: `E:\learning\project\AutoCodingEngineer\app\core\enums.py`
- Create: `E:\learning\project\AutoCodingEngineer\app\core\models\__init__.py`
- Create: `E:\learning\project\AutoCodingEngineer\app\core\models\task.py`
- Create: `E:\learning\project\AutoCodingEngineer\app\core\models\project_summary.py`
- Create: `E:\learning\project\AutoCodingEngineer\app\core\models\ranked_file.py`
- Create: `E:\learning\project\AutoCodingEngineer\app\core\models\analysis_result.py`
- Create: `E:\learning\project\AutoCodingEngineer\app\core\models\report.py`
- Create: `E:\learning\project\AutoCodingEngineer\app\modules\task_intake\__init__.py`
- Create: `E:\learning\project\AutoCodingEngineer\app\modules\task_intake\service.py`
- Create: `E:\learning\project\AutoCodingEngineer\app\modules\repo_scanner\__init__.py`
- Create: `E:\learning\project\AutoCodingEngineer\app\modules\repo_scanner\service.py`
- Create: `E:\learning\project\AutoCodingEngineer\app\modules\file_ranker\__init__.py`
- Create: `E:\learning\project\AutoCodingEngineer\app\modules\file_ranker\service.py`
- Create: `E:\learning\project\AutoCodingEngineer\app\modules\task_analyzer\__init__.py`
- Create: `E:\learning\project\AutoCodingEngineer\app\modules\task_analyzer\service.py`
- Create: `E:\learning\project\AutoCodingEngineer\app\modules\scope_analyzer\__init__.py`
- Create: `E:\learning\project\AutoCodingEngineer\app\modules\scope_analyzer\service.py`
- Create: `E:\learning\project\AutoCodingEngineer\app\modules\report_builder\__init__.py`
- Create: `E:\learning\project\AutoCodingEngineer\app\modules\report_builder\service.py`
- Create: `E:\learning\project\AutoCodingEngineer\app\pipelines\__init__.py`
- Create: `E:\learning\project\AutoCodingEngineer\app\pipelines\analysis_pipeline.py`
- Create: `E:\learning\project\AutoCodingEngineer\app\tools\__init__.py`
- Create: `E:\learning\project\AutoCodingEngineer\app\tools\file_tool.py`
- Create: `E:\learning\project\AutoCodingEngineer\app\tools\search_tool.py`
- Create: `E:\learning\project\AutoCodingEngineer\app\tools\git_tool.py`
- Create: `E:\learning\project\AutoCodingEngineer\app\tools\llm_client.py`
- Create: `E:\learning\project\AutoCodingEngineer\tests\conftest.py`
- Create: `E:\learning\project\AutoCodingEngineer\tests\modules\test_task_intake.py`
- Create: `E:\learning\project\AutoCodingEngineer\tests\modules\test_repo_scanner.py`
- Create: `E:\learning\project\AutoCodingEngineer\tests\modules\test_file_ranker.py`
- Create: `E:\learning\project\AutoCodingEngineer\tests\modules\test_task_analyzer.py`
- Create: `E:\learning\project\AutoCodingEngineer\tests\modules\test_scope_analyzer.py`
- Create: `E:\learning\project\AutoCodingEngineer\tests\modules\test_report_builder.py`
- Create: `E:\learning\project\AutoCodingEngineer\tests\pipelines\test_analysis_pipeline.py`
- Create: `E:\learning\project\AutoCodingEngineer\tests\fixtures\sample_repo\src\upload_service.py`
- Create: `E:\learning\project\AutoCodingEngineer\tests\fixtures\sample_repo\controllers\microphone_controller.py`
- Create: `E:\learning\project\AutoCodingEngineer\tests\fixtures\sample_repo\README.md`

### Task 1: Scaffold the project and toolchain

**Files:**
- Create: `E:\learning\project\AutoCodingEngineer\pyproject.toml`
- Create: `E:\learning\project\AutoCodingEngineer\README.md`
- Create: `E:\learning\project\AutoCodingEngineer\.env.example`

- [ ] **Step 1: Write the failing import smoke test**

```python
from importlib import import_module


def test_cli_module_importable():
    module = import_module("app.cli")
    assert module is not None
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python -m pytest tests/modules/test_task_intake.py -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'app'`

- [ ] **Step 3: Create the minimal packaging and dependency files**

Add a `pyproject.toml` that defines the project name, Python requirement, dependencies, and `pytest` / `ruff` config. Add a concise `README.md` and `.env.example`.

- [ ] **Step 4: Run test to verify it still fails for the next missing file**

Run: `python -m pytest tests/modules/test_task_intake.py -v`
Expected: FAIL with `ModuleNotFoundError` pointing to `app.cli`

- [ ] **Step 5: Commit**

```bash
git add pyproject.toml README.md .env.example tests/modules/test_task_intake.py
git commit -m "chore: initialize project packaging"
```

### Task 2: Add core models and task intake module

**Files:**
- Create: `E:\learning\project\AutoCodingEngineer\app\__init__.py`
- Create: `E:\learning\project\AutoCodingEngineer\app\core\__init__.py`
- Create: `E:\learning\project\AutoCodingEngineer\app\core\enums.py`
- Create: `E:\learning\project\AutoCodingEngineer\app\core\models\__init__.py`
- Create: `E:\learning\project\AutoCodingEngineer\app\core\models\task.py`
- Create: `E:\learning\project\AutoCodingEngineer\app\modules\task_intake\__init__.py`
- Create: `E:\learning\project\AutoCodingEngineer\app\modules\task_intake\service.py`
- Modify: `E:\learning\project\AutoCodingEngineer\tests\modules\test_task_intake.py`

- [ ] **Step 1: Write the failing task intake test**

```python
from pathlib import Path

from app.modules.task_intake.service import TaskIntakeService


def test_task_intake_builds_normalized_task(tmp_path: Path):
    project_path = tmp_path / "demo"
    project_path.mkdir()

    service = TaskIntakeService()
    task = service.build_task(
        description="修复上传接口中 IOT 表成功但 testMod 表缺失的问题",
        project_path=project_path,
        focus_files=["UploadService.cs"],
        focus_modules=["upload"],
    )

    assert task.description.startswith("修复上传接口")
    assert task.project_path == project_path.resolve()
    assert task.focus_files == ["UploadService.cs"]
    assert task.focus_modules == ["upload"]
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python -m pytest tests/modules/test_task_intake.py -v`
Expected: FAIL with missing module or class errors for `TaskIntakeService`

- [ ] **Step 3: Implement the Task model and intake service**

Create a `Task` Pydantic model with normalized list defaults and a `TaskIntakeService.build_task(...)` method that resolves the project path and returns a validated task object.

- [ ] **Step 4: Run test to verify it passes**

Run: `python -m pytest tests/modules/test_task_intake.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add app tests/modules/test_task_intake.py
git commit -m "feat: add task intake model and service"
```

### Task 3: Add repository scanning

**Files:**
- Create: `E:\learning\project\AutoCodingEngineer\app\core\models\project_summary.py`
- Create: `E:\learning\project\AutoCodingEngineer\app\modules\repo_scanner\__init__.py`
- Create: `E:\learning\project\AutoCodingEngineer\app\modules\repo_scanner\service.py`
- Create: `E:\learning\project\AutoCodingEngineer\app\tools\file_tool.py`
- Create: `E:\learning\project\AutoCodingEngineer\tests\modules\test_repo_scanner.py`
- Create: `E:\learning\project\AutoCodingEngineer\tests\fixtures\sample_repo\src\upload_service.py`
- Create: `E:\learning\project\AutoCodingEngineer\tests\fixtures\sample_repo\controllers\microphone_controller.py`
- Create: `E:\learning\project\AutoCodingEngineer\tests\fixtures\sample_repo\README.md`

- [ ] **Step 1: Write the failing repository scan test**

```python
from pathlib import Path

from app.modules.repo_scanner.service import RepoScannerService


def test_repo_scanner_summarizes_key_files(tmp_path: Path):
    (tmp_path / "src").mkdir()
    (tmp_path / "node_modules").mkdir()
    (tmp_path / "src" / "upload_service.py").write_text("def upload():\n    pass\n", encoding="utf-8")
    (tmp_path / "README.md").write_text("# demo\n", encoding="utf-8")

    service = RepoScannerService()
    summary = service.scan(tmp_path)

    assert summary.total_files == 2
    assert "python" in summary.detected_languages
    assert "node_modules" in summary.ignored_paths
    assert any(path.endswith("upload_service.py") for path in summary.key_files)
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python -m pytest tests/modules/test_repo_scanner.py -v`
Expected: FAIL because `RepoScannerService` or `ProjectSummary` is not implemented

- [ ] **Step 3: Implement repository scanning and summary models**

Add ignore-directory handling, file discovery, extension-to-language detection, and a short structure summary. Keep logic inside `RepoScannerService` with filesystem helpers in `file_tool.py`.

- [ ] **Step 4: Run test to verify it passes**

Run: `python -m pytest tests/modules/test_repo_scanner.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add app tests/modules/test_repo_scanner.py tests/fixtures
git commit -m "feat: add repository scanning"
```

### Task 4: Add file ranking

**Files:**
- Create: `E:\learning\project\AutoCodingEngineer\app\core\models\ranked_file.py`
- Create: `E:\learning\project\AutoCodingEngineer\app\modules\file_ranker\__init__.py`
- Create: `E:\learning\project\AutoCodingEngineer\app\modules\file_ranker\service.py`
- Create: `E:\learning\project\AutoCodingEngineer\app\tools\search_tool.py`
- Create: `E:\learning\project\AutoCodingEngineer\tests\modules\test_file_ranker.py`

- [ ] **Step 1: Write the failing file ranking test**

```python
from pathlib import Path

from app.core.models.project_summary import ProjectSummary
from app.core.models.task import Task
from app.modules.file_ranker.service import FileRankerService


def test_file_ranker_prioritizes_matching_upload_files(tmp_path: Path):
    upload_path = tmp_path / "src" / "upload_service.py"
    upload_path.parent.mkdir()
    upload_path.write_text("def upload_microphone_test_result():\n    return 'iot testmod'\n", encoding="utf-8")
    other_path = tmp_path / "src" / "report_builder.py"
    other_path.write_text("def build_report():\n    return 'report'\n", encoding="utf-8")

    task = Task(description="修复上传接口中 IOT 表成功但 testMod 表缺失的问题", project_path=tmp_path)
    summary = ProjectSummary(
        root_path=tmp_path,
        project_type="python",
        total_files=2,
        key_directories=["src"],
        key_files=[str(upload_path), str(other_path)],
        detected_languages=["python"],
        structure_summary="src/upload_service.py",
        ignored_paths=[],
    )

    service = FileRankerService()
    ranked = service.rank(task, summary)

    assert ranked[0].path.endswith("upload_service.py")
    assert ranked[0].score > ranked[1].score
    assert "upload" in ranked[0].reason.lower()
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python -m pytest tests/modules/test_file_ranker.py -v`
Expected: FAIL because `FileRankerService` or `RankedFile` is not implemented

- [ ] **Step 3: Implement keyword extraction and file ranking**

Create a simple keyword extractor, content matcher, weighted scoring rules, and readable ranking reasons. Limit the first version to deterministic heuristics.

- [ ] **Step 4: Run test to verify it passes**

Run: `python -m pytest tests/modules/test_file_ranker.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add app tests/modules/test_file_ranker.py
git commit -m "feat: add ranked file search"
```

### Task 5: Add task and scope analysis

**Files:**
- Create: `E:\learning\project\AutoCodingEngineer\app\core\models\analysis_result.py`
- Create: `E:\learning\project\AutoCodingEngineer\app\modules\task_analyzer\__init__.py`
- Create: `E:\learning\project\AutoCodingEngineer\app\modules\task_analyzer\service.py`
- Create: `E:\learning\project\AutoCodingEngineer\app\modules\scope_analyzer\__init__.py`
- Create: `E:\learning\project\AutoCodingEngineer\app\modules\scope_analyzer\service.py`
- Create: `E:\learning\project\AutoCodingEngineer\tests\modules\test_task_analyzer.py`
- Create: `E:\learning\project\AutoCodingEngineer\tests\modules\test_scope_analyzer.py`

- [ ] **Step 1: Write the failing analysis tests**

```python
from pathlib import Path

from app.core.models.ranked_file import RankedFile
from app.core.models.task import Task
from app.modules.scope_analyzer.service import ScopeAnalyzerService
from app.modules.task_analyzer.service import TaskAnalyzerService


def test_task_analyzer_marks_upload_issue_as_bug_fix(tmp_path: Path):
    task = Task(description="修复上传接口中 IOT 表成功但 testMod 表缺失的问题", project_path=tmp_path)
    ranked_files = [
        RankedFile(path="src/upload_service.py", score=0.95, reason="keyword hit", matched_keywords=["upload"], file_type=".py")
    ]

    analysis = TaskAnalyzerService().analyze(task, ranked_files)

    assert analysis.task_type == "bug_fix"
    assert analysis.risk_level in {"medium", "high"}
    assert analysis.solution_plan


def test_scope_analyzer_produces_allowed_and_forbidden_changes(tmp_path: Path):
    task = Task(description="修复上传接口中 IOT 表成功但 testMod 表缺失的问题", project_path=tmp_path)
    ranked_files = [
        RankedFile(path="src/upload_service.py", score=0.95, reason="keyword hit", matched_keywords=["upload"], file_type=".py")
    ]
    analysis = TaskAnalyzerService().analyze(task, ranked_files)

    scope = ScopeAnalyzerService().analyze(task, analysis, ranked_files)

    assert scope.allowed_changes
    assert scope.forbidden_changes
    assert scope.regression_test_suggestions
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `python -m pytest tests/modules/test_task_analyzer.py tests/modules/test_scope_analyzer.py -v`
Expected: FAIL because analyzer services or analysis models are not implemented

- [ ] **Step 3: Implement task and scope analysis**

Add task type heuristics, summary generation, resource suggestions, risk scoring, scope boundaries, and regression suggestions using deterministic rules based on task text and ranked files.

- [ ] **Step 4: Run tests to verify they pass**

Run: `python -m pytest tests/modules/test_task_analyzer.py tests/modules/test_scope_analyzer.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add app tests/modules/test_task_analyzer.py tests/modules/test_scope_analyzer.py
git commit -m "feat: add task and scope analysis"
```

### Task 6: Add reporting, pipeline, and CLI

**Files:**
- Create: `E:\learning\project\AutoCodingEngineer\app\core\models\report.py`
- Create: `E:\learning\project\AutoCodingEngineer\app\modules\report_builder\__init__.py`
- Create: `E:\learning\project\AutoCodingEngineer\app\modules\report_builder\service.py`
- Create: `E:\learning\project\AutoCodingEngineer\app\pipelines\__init__.py`
- Create: `E:\learning\project\AutoCodingEngineer\app\pipelines\analysis_pipeline.py`
- Create: `E:\learning\project\AutoCodingEngineer\app\cli.py`
- Create: `E:\learning\project\AutoCodingEngineer\app\main.py`
- Create: `E:\learning\project\AutoCodingEngineer\app\config.py`
- Create: `E:\learning\project\AutoCodingEngineer\app\tools\git_tool.py`
- Create: `E:\learning\project\AutoCodingEngineer\app\tools\llm_client.py`
- Create: `E:\learning\project\AutoCodingEngineer\tests\modules\test_report_builder.py`
- Create: `E:\learning\project\AutoCodingEngineer\tests\pipelines\test_analysis_pipeline.py`

- [ ] **Step 1: Write the failing report and pipeline tests**

```python
from pathlib import Path

from app.modules.report_builder.service import ReportBuilderService
from app.pipelines.analysis_pipeline import AnalysisPipeline


def test_report_builder_writes_json_and_markdown(tmp_path: Path, sample_task, sample_summary, sample_analysis, sample_scope):
    service = ReportBuilderService(output_root=tmp_path / "outputs")

    result = service.build(sample_task, sample_summary, sample_analysis, sample_scope)

    assert result.json_path.exists()
    assert result.markdown_path.exists()
    assert result.json_path.suffix == ".json"
    assert result.markdown_path.suffix == ".md"


def test_analysis_pipeline_runs_end_to_end(sample_repo_path: Path):
    pipeline = AnalysisPipeline()
    result = pipeline.run(
        description="修复上传接口中 IOT 表成功但 testMod 表缺失的问题",
        project_path=sample_repo_path,
    )

    assert result.analysis.task_type == "bug_fix"
    assert result.analysis.related_files
    assert result.report_paths.json_path.exists()
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `python -m pytest tests/modules/test_report_builder.py tests/pipelines/test_analysis_pipeline.py -v`
Expected: FAIL because report builder, pipeline, or fixtures are not implemented

- [ ] **Step 3: Implement the report builder, pipeline, CLI, and app entrypoint**

Write the orchestration layer that wires services together, create the output folders, serialize JSON, render Markdown sections, and expose a Typer CLI command for `python -m app.cli --project-path ... --task ...`.

- [ ] **Step 4: Run tests to verify they pass**

Run: `python -m pytest tests/modules/test_report_builder.py tests/pipelines/test_analysis_pipeline.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add app tests/modules/test_report_builder.py tests/pipelines/test_analysis_pipeline.py
git commit -m "feat: add reporting pipeline and cli"
```

### Task 7: Run final verification and document usage

**Files:**
- Modify: `E:\learning\project\AutoCodingEngineer\README.md`

- [ ] **Step 1: Add usage instructions to README**

Document setup, install, test, lint, and a sample CLI run using the MVP task analysis flow.

- [ ] **Step 2: Run the full test suite**

Run: `python -m pytest -v`
Expected: PASS

- [ ] **Step 3: Run lint checks**

Run: `python -m ruff check .`
Expected: PASS

- [ ] **Step 4: Smoke test the CLI**

Run: `python -m app.cli --project-path "E:\learning\project\AutoCodingEngineer\tests\fixtures\sample_repo" --task "修复上传接口中 IOT 表成功但 testMod 表缺失的问题"`
Expected: Outputs success text and creates files in `outputs/reports` and `outputs/json`

- [ ] **Step 5: Commit**

```bash
git add README.md
git commit -m "docs: add usage instructions"
```
