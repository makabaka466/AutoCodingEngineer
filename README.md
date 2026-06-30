# AutoCodingEngineer

`AutoCodingEngineer` 是一个面向本地代码仓库的任务分析 CLI。它读取任务描述和项目路径，扫描仓库、定位相关文件，并输出结构化 JSON 与 Markdown 分析报告。

## Tech Stack

- Python 3.12+
- Typer
- Pydantic v2
- pytest
- ruff

## Install

```bash
python -m pip install -e .[dev]
```

## Run Tests

```bash
python -m pytest -v
```

## Run Lint

```bash
python -m ruff check .
```

## CLI Usage

```bash
python -m app.cli ^
  --project-path "E:\learning\project\AutoCodingEngineer\tests\fixtures\sample_repo" ^
  --task "修复上传接口中 IOT 表成功但 testMod 表缺失的问题"
```

## CLI Options

- `--top-k 10`
- `--context-lines 5`
- `--output-dir outputs`
- `--include-snippets`
- `--no-snippets`
- `--mode analyze | plan-change | apply-change`
- `--analysis-json outputs/json/task-analysis-*.json`
- `--dry-run`
- `--apply`
- `--yes`
- `--allow-protected`
- `--confirm-token`
- `--max-changed-files`
- `--max-diff-lines`

示例：

```bash
python -m app.cli ^
  --project-path "E:\learning\project\AutoCodingEngineer\tests\fixtures\sample_repo" ^
  --task "优化上传接口事务一致性问题" ^
  --top-k 10 ^
  --context-lines 5 ^
  --include-snippets
```

运行成功后会在 `outputs/reports` 和 `outputs/json` 下生成报告文件。

## Controlled Change Usage

只分析：

```bash
python -m app.cli ^
  --project-path "E:\learning\project\AutoCodingEngineer\tests\fixtures\sample_repo" ^
  --task "修复上传接口中 IOT 表成功但 testMod 表缺失的问题" ^
  --mode analyze
```

生成修改计划但不落盘：

```bash
python -m app.cli ^
  --project-path "E:\learning\project\AutoCodingEngineer\tests\fixtures\sample_repo" ^
  --task "修复上传接口中 IOT 表成功但 testMod 表缺失的问题" ^
  --mode plan-change ^
  --dry-run
```

基于已有分析结果生成修改计划：

```bash
python -m app.cli ^
  --project-path "E:\learning\project\AutoCodingEngineer\tests\fixtures\sample_repo" ^
  --analysis-json "outputs/json/task-analysis-20260630-100808.json" ^
  --mode plan-change ^
  --dry-run
```

确认后应用修改：

```bash
python -m app.cli ^
  --project-path "E:\learning\project\AutoCodingEngineer\tests\fixtures\sample_repo" ^
  --task "修复上传接口中 IOT 表成功但 testMod 表缺失的问题" ^
  --mode apply-change ^
  --apply ^
  --yes
```

Protected 文件放行：

```bash
python -m app.cli ^
  --project-path "E:\learning\project\AutoCodingEngineer\tests\fixtures\sample_repo" ^
  --analysis-json "outputs/json/task-analysis-20260630-100808.json" ^
  --mode apply-change ^
  --apply ^
  --allow-protected ^
  --confirm-token "YES_APPLY_PROTECTED"
```
