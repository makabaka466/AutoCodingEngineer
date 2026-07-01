# Protected Patch Examples

## Dry Run

```bash
python -m app.cli ^
  --mode patch ^
  --repo "E:\learning\project\AutoCodingEngineer" ^
  --change-plan-file "outputs\json\change-plan-demo.json" ^
  --patch-file "patches\demo.patch"
```

This validates the patch, previews changed files, and writes a patch execution report without modifying files.

## Apply Without Confirmation

```bash
python -m app.cli ^
  --mode patch ^
  --repo "E:\learning\project\AutoCodingEngineer" ^
  --change-plan-file "outputs\json\change-plan-demo.json" ^
  --patch-file "patches\demo.patch" ^
  --patch-apply
```

This stays blocked because real writes still require `--patch-yes`.

## Apply With Confirmation

```bash
python -m app.cli ^
  --mode patch ^
  --repo "E:\learning\project\AutoCodingEngineer" ^
  --change-plan-file "outputs\json\change-plan-demo.json" ^
  --patch-file "patches\demo.patch" ^
  --patch-apply ^
  --patch-yes
```

This allows real file writes inside the `ChangePlan` boundary.

## Auto Rollback

```bash
python -m app.cli ^
  --mode patch ^
  --repo "E:\learning\project\AutoCodingEngineer" ^
  --change-plan-file "outputs\json\change-plan-demo.json" ^
  --patch-file "patches\demo.patch" ^
  --patch-apply ^
  --patch-yes ^
  --patch-auto-rollback
```

If patch application fails after backups are created, the executor attempts to restore original file contents.

## Full Pipeline Integration

```bash
python -m app.cli ^
  --mode full ^
  --repo "E:\learning\project\AutoCodingEngineer" ^
  --task "Fix tracked file regression" ^
  --full-enable-patch ^
  --full-patch-file "patches\demo.patch" ^
  --full-patch-dry-run
```

This inserts the protected patch stage between analysis and test.
