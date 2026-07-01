# Git Workflow Scenarios

## Scenario 1: Dry Run Planning

Use `git-workflow` to inspect repository state and generate branch, commit, PR, and workflow report artifacts without changing git state.

```bash
python -m app.cli ^
  --project-path "E:\learning\project\AutoCodingEngineer" ^
  --mode git-workflow ^
  --task "Fix tracked file regression"
```

## Scenario 2: Restrict Planning To Known Changed Files

If a previous change report already defined the intended scope, reuse it to avoid mixing unrelated dirty files into the workflow plan.

```bash
python -m app.cli ^
  --project-path "E:\learning\project\AutoCodingEngineer" ^
  --mode git-workflow ^
  --task "Fix tracked file regression" ^
  --change-report "outputs/json/change-report-20260701-120000.json"
```

You can also pass scope directly:

```bash
python -m app.cli ^
  --project-path "E:\learning\project\AutoCodingEngineer" ^
  --mode git-workflow ^
  --task "Fix tracked file regression" ^
  --git-allowed-file "src/upload_service.py"
```

## Scenario 3: Create A Task Branch

Branch creation is local-only and requires explicit opt-in.

```bash
python -m app.cli ^
  --project-path "E:\learning\project\AutoCodingEngineer" ^
  --mode git-workflow ^
  --task "Fix tracked file regression" ^
  --git-create-branch ^
  --git-yes
```

## Scenario 4: Create A Local Commit

Commit creation stages current changed files and creates a local commit. It is blocked unless `--git-yes` is supplied.

```bash
python -m app.cli ^
  --project-path "E:\learning\project\AutoCodingEngineer" ^
  --mode git-workflow ^
  --task "Fix tracked file regression" ^
  --git-commit ^
  --git-yes
```

## Boundaries

- This MVP only supports local Git inspection, branch creation, staging, and commit creation.
- It does not push, pull, merge, rebase, reset, stash, or open remote PRs.
- PR output is a local Markdown and JSON draft for later manual use.
