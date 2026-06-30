# AutoCodingEngineer

`AutoCodingEngineer` 是一个面向本地代码仓库的任务分析 CLI。它读取任务描述和项目路径，扫描仓库、定位相关文件，生成结构化分析报告，并支持受控代码修改后的自动测试验证与证据留存。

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
- `--mode analyze | plan-change | apply-change | test`
- `--analysis-json outputs/json/task-analysis-*.json`
- `--dry-run`
- `--apply`
- `--yes`
- `--allow-protected`
- `--confirm-token`
- `--max-changed-files`
- `--max-diff-lines`
- `--run-tests`
- `--skip-tests`
- `--test-timeout`
- `--test-command`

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

## Test Verification Usage

独立执行测试验证：

```bash
python -m app.cli ^
  --project-path "E:\learning\project\AutoCodingEngineer" ^
  --mode test
```

应用修改后自动执行测试：

```bash
python -m app.cli ^
  --project-path "E:\learning\project\AutoCodingEngineer\tests\fixtures\sample_repo" ^
  --task "修复上传接口中 IOT 表成功但 testMod 表缺失的问题" ^
  --mode apply-change ^
  --apply ^
  --yes ^
  --run-tests
```

手动指定测试命令：

```bash
python -m app.cli ^
  --project-path "E:\learning\project\AutoCodingEngineer" ^
  --mode test ^
  --test-command "python -m pytest -v"
```

指定测试超时：

```bash
python -m app.cli ^
  --project-path "E:\learning\project\AutoCodingEngineer" ^
  --mode test ^
  --test-timeout 180
```

## Safe Test Command Whitelist

当前版本默认仅允许以下安全命令族进入执行阶段：

- `python -m pytest -v`
- `python -m ruff check .`
- `dotnet build`
- `dotnet test`
- `npm test`
- `npm run lint`
- `npm run typecheck`

以下类型命令会被拒绝：

- 链式或带管道命令，如 `&&`、`||`、`|`、`;`、重定向
- 发布、部署、迁移、删库删表类命令
- 指向项目目录外脚本的命令

## Test Outputs

测试验证会生成以下产物：

- `outputs/reports/test-report-时间戳.md`
- `outputs/json/test-report-时间戳.json`
- `outputs/test-logs/时间戳/`

当使用 `apply-change --run-tests` 时，change report 也会记录：

- 是否执行了测试
- 测试是否通过
- test report Markdown 路径
- test report JSON 路径
