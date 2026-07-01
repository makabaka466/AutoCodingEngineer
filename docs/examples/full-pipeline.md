# Full Pipeline Examples

## Minimal Run

```bash
python -m app.cli ^
  --repo "E:\learning\project\AutoCodingEngineer" ^
  --mode full ^
  --task "Fix tracked file regression"
```

This runs the safe orchestration path and always attempts to write a final task report.

## Enable Patch Dry Run

```bash
python -m app.cli ^
  --repo "E:\learning\project\AutoCodingEngineer" ^
  --mode full ^
  --task "Fix tracked file regression" ^
  --full-enable-patch ^
  --full-patch-file "patches\demo.patch" ^
  --full-patch-dry-run
```

This inserts the protected patch stage before the test stage without writing files.

## Enable Repair Dry Run

```bash
python -m app.cli ^
  --repo "E:\learning\project\AutoCodingEngineer" ^
  --mode full ^
  --task "Fix tracked file regression" ^
  --repair-on-fail ^
  --repair-dry-run ^
  --max-repair-rounds 1
```

This allows the repair stage to analyze failures without applying risky file changes.

## Allow Local Git Commit

```bash
python -m app.cli ^
  --repo "E:\learning\project\AutoCodingEngineer" ^
  --mode full ^
  --task "Fix tracked file regression" ^
  --git-create-branch ^
  --git-commit ^
  --git-yes
```

Without `--git-yes`, the git stage stays in planning mode and only generates report artifacts.

## Output Artifacts

Typical generated files:

- `outputs/reports/final-task-report-<timestamp>.md`
- `outputs/json/final-task-report-<timestamp>.json`
- `outputs/reports/pr-description-<timestamp>.md`
- `outputs/json/pr-description-<timestamp>.json`
- `outputs/reports/git-workflow-report-<timestamp>.md`
- `outputs/json/git-workflow-report-<timestamp>.json`

## Common Blocked Scenarios

- patch stage was enabled but the patch touched files outside `allowed_files`
- patch apply was requested without `--full-patch-yes`
- patch diff exceeded the configured limits
- test stage failed and `--repair-on-fail` was not enabled
- repair stage failed and git is restricted to success-only flow
- git create branch or commit requested without `--git-yes`
- repository status is dirty outside the allowed scope
