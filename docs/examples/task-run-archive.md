# Task Run Archive Scenarios

## Full Pipeline With Default Archive

```bash
python -m app.cli ^
  --repo "E:\learning\project\AutoCodingEngineer" ^
  --mode full ^
  --task "Fix tracked file regression"
```

This writes:

- final task report
- final task JSON
- task-run archive Markdown / JSON
- artifact index JSON

## Full Pipeline With Archive Disabled

```bash
python -m app.cli ^
  --repo "E:\learning\project\AutoCodingEngineer" ^
  --mode full ^
  --task "Fix tracked file regression" ^
  --full-disable-archive
```

Use this when you only want the normal full-pipeline outputs.

## Build Archive From An Existing Full Result

```bash
python -m app.cli ^
  --repo "E:\learning\project\AutoCodingEngineer" ^
  --mode archive ^
  --full-result-json "outputs\json\final-task-report-demo.json"
```

## What The Artifact Index Captures

The archive layer indexes paths such as:

- analysis report / JSON
- change-plan report / JSON
- patch report / JSON
- test report / JSON
- test log index
- repair report / JSON
- git workflow report / JSON
- PR description / JSON
- final report / JSON
- archive report / JSON

## Common Audit Signals

Examples you will see in the archive:

- patch blocked because `--patch-yes` was missing
- git workflow blocked because `--git-yes` was missing
- test failed and repair-loop was skipped
- manual review required before patch apply
- missing artifact files kept in the artifact index for audit visibility
