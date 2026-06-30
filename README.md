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

运行成功后会在 `outputs/reports` 和 `outputs/json` 下生成报告文件。
