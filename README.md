# AutoCodingEngineer

`AutoCodingEngineer` is a local-first engineering assistant CLI for repository analysis, controlled code change planning, test verification, and bounded repair-loop analysis.

## Tech Stack

- Python 3.12+
- Typer
- Pydantic v2
- pytest
- Ruff
- Optional local Ollama integration

## Install

```bash
python -m pip install -e .[dev]
```

## Verification

```bash
python -m pytest -v
python -m ruff check .
```

## CLI Modes

- `--mode analyze`
- `--mode plan-change`
- `--mode apply-change`
- `--mode test`
- `--mode repair-loop`
- `--mode git-workflow`
- `--mode patch`
- `--mode full`
- `--mode archive`

## Common Options

- `--project-path`
- `--task`
- `--analysis-json`
- `--dry-run`
- `--apply`
- `--yes`
- `--run-tests`
- `--repair-on-fail`
- `--max-repair-rounds`
- `--repair-dry-run`
- `--repair-apply`
- `--repair-yes`
- `--repair-max-diff-lines`
- `--repair-max-changed-files`
- `--test-report`
- `--change-report`
- `--analysis-report`
- `--git-allowed-file`
- `--git-create-branch`
- `--git-branch-name`
- `--git-commit`
- `--git-commit-message`
- `--git-yes`
- `--patch-file`
- `--change-plan-file`
- `--patch-dry-run`
- `--patch-apply`
- `--patch-yes`
- `--patch-auto-rollback`
- `--patch-max-diff-lines`
- `--patch-max-changed-files`
- `--patch-allowed-file`
- `--patch-protected-file`
- `--full-stop-on-analysis-risk`
- `--full-stop-on-test-fail`
- `--full-continue-on-repair-fail`
- `--full-git-on-success-only`
- `--full-enable-patch`
- `--full-patch-file`
- `--full-patch-dry-run`
- `--full-patch-apply`
- `--full-patch-yes`
- `--full-patch-auto-rollback`
- `--full-result-json`
- `--archive-include-missing-artifacts`
- `--archive-disabled`
- `--full-disable-archive`
- `--full-archive-include-missing-artifacts`
- `--llm`
- `--no-llm`
- `--ollama-model`
- `--ollama-base-url`

## Analyze

```bash
python -m app.cli ^
  --project-path "E:\learning\project\AutoCodingEngineer\tests\fixtures\sample_repo" ^
  --task "Repair the upload flow where IOT succeeds but testMod is missing" ^
  --mode analyze
```

## Plan A Controlled Change

```bash
python -m app.cli ^
  --project-path "E:\learning\project\AutoCodingEngineer\tests\fixtures\sample_repo" ^
  --task "Repair the upload flow where IOT succeeds but testMod is missing" ^
  --mode plan-change ^
  --dry-run
```

## Apply A Controlled Change

```bash
python -m app.cli ^
  --project-path "E:\learning\project\AutoCodingEngineer\tests\fixtures\sample_repo" ^
  --task "Repair the upload flow where IOT succeeds but testMod is missing" ^
  --mode apply-change ^
  --apply ^
  --yes
```

## Run Verification

```bash
python -m app.cli ^
  --project-path "E:\learning\project\AutoCodingEngineer" ^
  --mode test
```

You can also pass a manual safe command:

```bash
python -m app.cli ^
  --project-path "E:\learning\project\AutoCodingEngineer" ^
  --mode test ^
  --test-command "python -m pytest -v"
```

## Repair Loop

Use repair-loop when a test report already exists and you want a bounded failure-analysis pass plus a repair recommendation.

```bash
python -m app.cli ^
  --project-path "E:\learning\project\AutoCodingEngineer" ^
  --mode repair-loop ^
  --test-report "outputs/json/test-report-20260630-150000.json" ^
  --change-report "outputs/json/change-report-20260630-145800.json" ^
  --repair-dry-run ^
  --max-repair-rounds 1
```

To allow bounded low-risk repair execution, you must explicitly opt in:

```bash
python -m app.cli ^
  --project-path "E:\learning\project\AutoCodingEngineer" ^
  --mode repair-loop ^
  --test-report "outputs/json/test-report-20260630-150000.json" ^
  --change-report "outputs/json/change-report-20260630-145800.json" ^
  --max-repair-rounds 1 ^
  --repair-apply ^
  --repair-yes
```

To trigger repair-loop automatically after a failed apply-change verification run:

```bash
python -m app.cli ^
  --project-path "E:\learning\project\AutoCodingEngineer\tests\fixtures\sample_repo" ^
  --task "Repair the upload flow where IOT succeeds but testMod is missing" ^
  --mode apply-change ^
  --apply ^
  --yes ^
  --run-tests ^
  --repair-on-fail ^
  --max-repair-rounds 1 ^
  --repair-apply ^
  --repair-yes
```

## Git Workflow

Use `git-workflow` to generate local branch, commit, PR draft, and workflow report artifacts.

```bash
python -m app.cli ^
  --project-path "E:\learning\project\AutoCodingEngineer" ^
  --mode git-workflow ^
  --task "Fix tracked file regression"
```

To create a local branch:

```bash
python -m app.cli ^
  --project-path "E:\learning\project\AutoCodingEngineer" ^
  --mode git-workflow ^
  --task "Fix tracked file regression" ^
  --git-create-branch ^
  --git-yes
```

To create a local commit:

```bash
python -m app.cli ^
  --project-path "E:\learning\project\AutoCodingEngineer" ^
  --mode git-workflow ^
  --task "Fix tracked file regression" ^
  --git-commit ^
  --git-yes
```

See [docs/examples/git-workflow-scenarios.md](docs/examples/git-workflow-scenarios.md) for more examples.

## Protected Patch Mode

Use `--mode patch` to run a guarded local patch execution flow.

Key rules:

- a `ChangePlan` is required before real writes
- dry-run is the default behavior
- real writes require both `--patch-apply` and `--patch-yes`
- target files must stay inside `allowed_files`
- `protected_files` are always blocked
- diff size is checked before execution
- real writes create backups and may roll back on failure

Dry-run example:

```bash
python -m app.cli ^
  --repo "E:\learning\project\AutoCodingEngineer" ^
  --mode patch ^
  --task "Fix tracked file regression" ^
  --patch-file "patches\demo.patch"
```

Apply with explicit confirmation:

```bash
python -m app.cli ^
  --repo "E:\learning\project\AutoCodingEngineer" ^
  --mode patch ^
  --change-plan-file "outputs\json\change-plan-demo.json" ^
  --patch-file "patches\demo.patch" ^
  --patch-apply ^
  --patch-yes
```

Auto rollback example:

```bash
python -m app.cli ^
  --repo "E:\learning\project\AutoCodingEngineer" ^
  --mode patch ^
  --change-plan-file "outputs\json\change-plan-demo.json" ^
  --patch-file "patches\demo.patch" ^
  --patch-apply ^
  --patch-yes ^
  --patch-auto-rollback
```

Outputs:

- `outputs/reports/patch-execution-report-<timestamp>.md`
- `outputs/json/patch-execution-report-<timestamp>.json`
- `outputs/backups/<task_id>/...`

See [docs/examples/protected-patch.md](docs/examples/protected-patch.md) for more examples.

## Full Pipeline Mode

Use `--mode full` to run the safe end-to-end local orchestration flow:

- analysis
- optional protected patch stage
- test
- optional repair-loop
- optional local git workflow planning
- final task report

Minimal run:

```bash
python -m app.cli ^
  --repo "E:\learning\project\AutoCodingEngineer" ^
  --mode full ^
  --task "Fix tracked file regression"
```

Enable repair-loop in dry-run mode:

```bash
python -m app.cli ^
  --repo "E:\learning\project\AutoCodingEngineer" ^
  --mode full ^
  --task "Fix tracked file regression" ^
  --repair-on-fail ^
  --repair-dry-run ^
  --max-repair-rounds 1
```

Enable patch stage in dry-run mode:

```bash
python -m app.cli ^
  --repo "E:\learning\project\AutoCodingEngineer" ^
  --mode full ^
  --task "Fix tracked file regression" ^
  --full-enable-patch ^
  --full-patch-file "patches\demo.patch" ^
  --full-patch-dry-run
```

Allow local branch and commit creation:

```bash
python -m app.cli ^
  --repo "E:\learning\project\AutoCodingEngineer" ^
  --mode full ^
  --task "Fix tracked file regression" ^
  --git-create-branch ^
  --git-commit ^
  --git-yes
```

Notes:

- repair-loop is not entered unless `--repair-on-fail` is supplied
- patch stage is not entered unless `--full-enable-patch` is supplied
- protected patch real writes require `--full-patch-apply` and `--full-patch-yes`
- local git branch and commit actions still require `--git-yes`
- the tool does not auto-push
- the tool does not auto-create a remote PR
- final reports are written under `outputs/reports/` and `outputs/json/`

See [docs/examples/full-pipeline.md](docs/examples/full-pipeline.md) for more examples.

## Task Run Archive Mode

`TaskRun Archive` is the unified execution archive for one full task run. It captures:

- stage timeline
- generated reports and JSON artifacts
- artifact index
- decision log
- risk audit
- confirmation log
- manual review items
- next-action suggestions

`final report` explains the run outcome. `TaskRun Archive` is the audit-friendly record that
collects the run timeline, artifacts, review points, and follow-up guidance in one place.

Default full-mode behavior:

- `--mode full` generates the final report
- then it generates `TaskRun Archive`
- use `--full-disable-archive` to skip the archive stage

Standalone archive mode:

```bash
python -m app.cli ^
  --repo "E:\learning\project\AutoCodingEngineer" ^
  --mode archive ^
  --full-result-json "outputs\json\final-task-report-demo.json"
```

Archive outputs:

- `outputs/reports/task-run-archive-<timestamp>.md`
- `outputs/json/task-run-archive-<timestamp>.json`
- `outputs/json/artifact-index-<timestamp>.json`

Use `--archive-include-missing-artifacts` to keep missing artifact records in the index. This is
enabled by default so audit output can show expected-but-missing files.

See [docs/examples/task-run-archive.md](docs/examples/task-run-archive.md) for archive scenarios.

## LLM Boundaries

Local LLM support is optional and disabled by default.

- It may assist with task analysis and failure analysis.
- It does not modify code directly.
- It does not generate executable shell commands.
- It does not bypass patch validation, diff guard, protected rules, or test verification.

## Repair Execution Boundaries

Low-risk repair execution is intentionally conservative.

- `--repair-dry-run` has higher priority than `--repair-apply`
- without both `--repair-apply` and `--repair-yes`, repair-loop never writes files
- `guard_blocked`, `command_not_found`, `timeout`, and `unknown_error` stay blocked
- `high` and `blocked` protected files are never auto-repaired
- `test_failed` remains manual by default in MVP-04.5

## Safe Test Command Whitelist

The current safe verification set includes:

- `python -m pytest -v`
- `python -m ruff check .`
- `dotnet build`
- `dotnet test`
- `npm test`
- `npm run lint`
- `npm run typecheck`

Blocked examples include:

- shell chaining and redirection
- publish and deployment commands
- destructive filesystem commands
- commands that target scripts outside the project root

## Output Artifacts

The CLI writes reports to:

- `outputs/reports/`
- `outputs/json/`
- `outputs/test-logs/`

Repair-loop additionally writes:

- `outputs/reports/repair-loop-report-<timestamp>.md`
- `outputs/json/repair-loop-report-<timestamp>.json`
