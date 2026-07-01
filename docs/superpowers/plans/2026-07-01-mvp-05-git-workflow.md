# MVP-05 Git Workflow Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add a local-only Git workflow layer that can inspect repository state, plan task branches, generate commit messages and PR descriptions, optionally create a branch, optionally create a commit, and write a consolidated Git workflow report.

**Architecture:** Keep Git workflow independent from analysis/change/test/repair execution. Introduce small focused modules for Git status, branch planning, commit planning, PR description building, and workflow reporting. The `git-workflow` pipeline will consume existing task/report artifacts without changing existing execution pipelines.

**Tech Stack:** Python 3.12, Pydantic, Typer, pytest, Ruff, native Git via `subprocess.run(..., shell=False)`

---

### Task 1: Git Models And Git Tool

**Files:**
- Create: `app/core/models/git_models.py`
- Replace: `app/tools/git_tool.py`
- Test: `tests/tools/test_git_tool.py`

- [ ] **Step 1: Write the failing tests**

```python
def test_git_tool_detects_git_repo(tmp_path):
    ...


def test_git_tool_parses_porcelain_status(tmp_path):
    ...
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `D:\python312\python.exe -m pytest tests/tools/test_git_tool.py -v`
Expected: FAIL because git workflow models and tool methods do not exist yet

- [ ] **Step 3: Write minimal implementation**

```python
class GitTool:
    def is_git_repo(self, project_path: Path) -> bool:
        ...
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `D:\python312\python.exe -m pytest tests/tools/test_git_tool.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add app/core/models/git_models.py app/tools/git_tool.py tests/tools/test_git_tool.py
git commit -m "feat: add git models and git tool"
```

### Task 2: Git Status Checker

**Files:**
- Create: `app/modules/git_status_checker/__init__.py`
- Create: `app/modules/git_status_checker/service.py`
- Test: `tests/modules/test_git_status_checker.py`

- [ ] **Step 1: Write the failing tests**

```python
def test_git_status_checker_blocks_non_git_repo():
    ...


def test_git_status_checker_detects_dirty_tree_outside_task_scope():
    ...
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `D:\python312\python.exe -m pytest tests/modules/test_git_status_checker.py -v`
Expected: FAIL because the status checker module does not exist yet

- [ ] **Step 3: Write minimal implementation**

```python
class GitStatusCheckerService:
    def inspect(self, project_path: Path, allowed_changed_files: list[str] | None = None) -> GitStatus:
        ...
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `D:\python312\python.exe -m pytest tests/modules/test_git_status_checker.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add app/modules/git_status_checker tests/modules/test_git_status_checker.py
git commit -m "feat: add git status checker"
```

### Task 3: Branch Planner

**Files:**
- Create: `app/modules/branch_planner/__init__.py`
- Create: `app/modules/branch_planner/service.py`
- Test: `tests/modules/test_branch_planner.py`

- [ ] **Step 1: Write the failing tests**

```python
def test_branch_planner_generates_safe_branch_name():
    ...


def test_branch_planner_falls_back_when_slug_cannot_be_built():
    ...
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `D:\python312\python.exe -m pytest tests/modules/test_branch_planner.py -v`
Expected: FAIL because the branch planner module does not exist yet

- [ ] **Step 3: Write minimal implementation**

```python
class BranchPlannerService:
    def build(...):
        ...
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `D:\python312\python.exe -m pytest tests/modules/test_branch_planner.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add app/modules/branch_planner tests/modules/test_branch_planner.py
git commit -m "feat: add branch planner"
```

### Task 4: Commit Message Builder

**Files:**
- Create: `app/modules/commit_message_builder/__init__.py`
- Create: `app/modules/commit_message_builder/service.py`
- Test: `tests/modules/test_commit_message_builder.py`

- [ ] **Step 1: Write the failing tests**

```python
def test_commit_message_builder_generates_fix_message_for_bug_fix():
    ...


def test_commit_message_builder_blocks_commit_when_tests_failed():
    ...
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `D:\python312\python.exe -m pytest tests/modules/test_commit_message_builder.py -v`
Expected: FAIL because the commit message builder does not exist yet

- [ ] **Step 3: Write minimal implementation**

```python
class CommitMessageBuilderService:
    def build(...):
        ...
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `D:\python312\python.exe -m pytest tests/modules/test_commit_message_builder.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add app/modules/commit_message_builder tests/modules/test_commit_message_builder.py
git commit -m "feat: add commit message builder"
```

### Task 5: PR Description Builder

**Files:**
- Create: `app/modules/pr_description_builder/__init__.py`
- Create: `app/modules/pr_description_builder/service.py`
- Test: `tests/modules/test_pr_description_builder.py`

- [ ] **Step 1: Write the failing tests**

```python
def test_pr_description_builder_writes_markdown_and_json():
    ...
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `D:\python312\python.exe -m pytest tests/modules/test_pr_description_builder.py -v`
Expected: FAIL because the PR description builder does not exist yet

- [ ] **Step 3: Write minimal implementation**

```python
class PRDescriptionBuilderService:
    def build(...):
        ...
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `D:\python312\python.exe -m pytest tests/modules/test_pr_description_builder.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add app/modules/pr_description_builder tests/modules/test_pr_description_builder.py
git commit -m "feat: add pr description builder"
```

### Task 6: Git Workflow Report Builder

**Files:**
- Create: `app/modules/git_workflow_report_builder/__init__.py`
- Create: `app/modules/git_workflow_report_builder/service.py`
- Test: `tests/modules/test_git_workflow_report_builder.py`

- [ ] **Step 1: Write the failing tests**

```python
def test_git_workflow_report_builder_writes_markdown_and_json():
    ...
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `D:\python312\python.exe -m pytest tests/modules/test_git_workflow_report_builder.py -v`
Expected: FAIL because the report builder module does not exist yet

- [ ] **Step 3: Write minimal implementation**

```python
class GitWorkflowReportBuilderService:
    def build(...):
        ...
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `D:\python312\python.exe -m pytest tests/modules/test_git_workflow_report_builder.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add app/modules/git_workflow_report_builder tests/modules/test_git_workflow_report_builder.py
git commit -m "feat: add git workflow report builder"
```

### Task 7: Git Workflow Pipeline

**Files:**
- Create: `app/pipelines/git_workflow_pipeline.py`
- Test: `tests/pipelines/test_git_workflow_pipeline.py`

- [ ] **Step 1: Write the failing tests**

```python
def test_git_workflow_pipeline_dry_run_generates_plans_and_reports():
    ...


def test_git_workflow_pipeline_blocks_commit_without_git_yes():
    ...
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `D:\python312\python.exe -m pytest tests/pipelines/test_git_workflow_pipeline.py -v`
Expected: FAIL because the pipeline does not exist yet

- [ ] **Step 3: Write minimal implementation**

```python
class GitWorkflowPipeline:
    def run(...):
        ...
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `D:\python312\python.exe -m pytest tests/pipelines/test_git_workflow_pipeline.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add app/pipelines/git_workflow_pipeline.py tests/pipelines/test_git_workflow_pipeline.py
git commit -m "feat: add git workflow pipeline"
```

### Task 8: CLI Integration

**Files:**
- Modify: `app/cli.py`
- Test: `tests/modules/test_cli_git_workflow.py`

- [ ] **Step 1: Write the failing tests**

```python
def test_cli_mode_git_workflow_runs_dry_run():
    ...


def test_cli_mode_git_workflow_requires_git_yes_for_commit():
    ...
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `D:\python312\python.exe -m pytest tests/modules/test_cli_git_workflow.py -v`
Expected: FAIL because the new git workflow mode and flags do not exist yet

- [ ] **Step 3: Write minimal implementation**

```python
if mode == "git-workflow":
    ...
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `D:\python312\python.exe -m pytest tests/modules/test_cli_git_workflow.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add app/cli.py tests/modules/test_cli_git_workflow.py
git commit -m "feat: add git workflow cli mode"
```

### Task 9: Documentation And Full Verification

**Files:**
- Modify: `README.md`
- Create: `docs/examples/git-workflow-scenarios.md`

- [ ] **Step 1: Add git workflow usage docs**

```markdown
## Git Workflow

Use `--mode git-workflow` to produce branch, commit, and PR planning artifacts.
```

- [ ] **Step 2: Run focused verification**

Run: `D:\python312\python.exe -m pytest tests/tools/test_git_tool.py tests/modules/test_git_status_checker.py tests/modules/test_branch_planner.py tests/modules/test_commit_message_builder.py tests/modules/test_pr_description_builder.py tests/modules/test_git_workflow_report_builder.py tests/pipelines/test_git_workflow_pipeline.py tests/modules/test_cli_git_workflow.py -v`
Expected: PASS

- [ ] **Step 3: Run full verification**

Run: `D:\python312\python.exe -m pytest -v`
Expected: PASS

- [ ] **Step 4: Run lint verification**

Run: `D:\python312\python.exe -m ruff check .`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add README.md docs/examples/git-workflow-scenarios.md
git commit -m "docs: add git workflow examples"
```
