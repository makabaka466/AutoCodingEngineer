# Low-Risk Repair Execution

## Dry-Run Repair Loop

```bash
python -m app.cli ^
  --project-path "E:\learning\project\AutoCodingEngineer" ^
  --mode repair-loop ^
  --test-report "outputs/json/test-report-20260630-150000.json" ^
  --change-report "outputs/json/change-report-20260630-145800.json" ^
  --repair-dry-run ^
  --max-repair-rounds 1
```

Expected behavior:

- analyze the failed verification evidence
- create a bounded repair plan
- produce a repair-loop report
- do not write any source files

## Apply A Low-Risk Repair

```bash
python -m app.cli ^
  --project-path "E:\learning\project\AutoCodingEngineer" ^
  --mode repair-loop ^
  --test-report "outputs/json/test-report-20260630-150000.json" ^
  --change-report "outputs/json/change-report-20260630-145800.json" ^
  --repair-apply ^
  --repair-yes ^
  --repair-max-changed-files 2 ^
  --repair-max-diff-lines 80
```

Expected behavior:

- only proceed when repair safety policy returns `allow`
- generate a low-risk patch plan
- validate the patch plan
- apply the patch
- rerun diff guard
- rerun test verification
- write per-round execution results into the repair-loop report
