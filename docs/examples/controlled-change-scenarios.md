# Controlled Change Scenarios

## Scenario 1: Dry-run plan for upload logging

Command:

```bash
python -m app.cli \
  --project-path "E:/learning/project/demo" \
  --task "给上传接口增加日志" \
  --mode plan-change \
  --dry-run
```

Expected:

- No file is written.
- Candidate files and patch operation counts are shown.
- Review can continue before any apply step.

## Scenario 2: Apply a low-risk change with explicit confirmation

Command:

```bash
python -m app.cli \
  --project-path "E:/learning/project/demo" \
  --task "给上传接口增加日志" \
  --mode apply-change \
  --apply \
  --yes
```

Expected:

- Backup is created first.
- Patch is applied only after explicit confirmation.
- Diff guard runs and change report is emitted.

## Scenario 3: Protected file requires stronger confirmation

Command:

```bash
python -m app.cli \
  --project-path "E:/learning/project/demo" \
  --analysis-json "outputs/json/task-analysis-xxx.json" \
  --mode apply-change \
  --apply \
  --allow-protected \
  --confirm-token "YES_APPLY_PROTECTED"
```

Expected:

- Protected status is recorded.
- High-risk changes require a stronger token.
- Change report records the confirmation details.
