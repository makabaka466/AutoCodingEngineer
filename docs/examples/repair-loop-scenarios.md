# Repair Loop Scenarios

## Scenario 1: Analyze An Existing Failed Verification Run

```bash
python -m app.cli ^
  --project-path "E:\learning\project\AutoCodingEngineer" ^
  --mode repair-loop ^
  --test-report "outputs/json/test-report-20260630-150000.json" ^
  --change-report "outputs/json/change-report-20260630-145800.json" ^
  --repair-dry-run
```

Expected outcome:

- Loads existing test and change reports
- Builds `FailureContext`
- Produces `FailureAnalysis`
- Produces `RepairPlan`
- Writes a repair-loop Markdown and JSON report
- Does not modify source files

## Scenario 2: Trigger Repair Loop After Apply-Change Test Failure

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

Expected outcome:

- Applies the bounded patch plan
- Runs verification
- Detects failed verification
- Invokes repair-loop automatically
- Produces a repair-loop report
- Stops after one bounded dry-run repair round

## Scenario 3: Optional LLM-Assisted Failure Analysis

```bash
python -m app.cli ^
  --project-path "E:\learning\project\AutoCodingEngineer" ^
  --mode repair-loop ^
  --test-report "outputs/json/test-report-20260630-150000.json" ^
  --change-report "outputs/json/change-report-20260630-145800.json" ^
  --repair-dry-run ^
  --llm ^
  --ollama-model "deepseek-r1:8b"
```

Expected outcome:

- Uses the rule-based analyzer first
- Optionally merges local LLM failure-analysis hints
- Keeps all existing safety gates in place
- Never lets the model modify code directly
