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
- `--test-report`
- `--change-report`
- `--analysis-report`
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
  --repair-dry-run ^
  --max-repair-rounds 1
```

## LLM Boundaries

Local LLM support is optional and disabled by default.

- It may assist with task analysis and failure analysis.
- It does not modify code directly.
- It does not generate executable shell commands.
- It does not bypass patch validation, diff guard, protected rules, or test verification.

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
