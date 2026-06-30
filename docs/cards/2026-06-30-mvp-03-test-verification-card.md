# 开发卡片：AutoCodingEngineer MVP-03 自动测试验证模块

## 一、版本信息

- 项目：`AutoCodingEngineer`
- 当前开发分支：`codex/mvp-03-test-verification`
- 本轮目标：在现有分析与受控修改能力基础上，补齐“修改后自动验证”链路

当前已完成基础阶段：

```text
MVP-01.5 分析能力加固版
MVP-02 受控代码修改模块
MVP-02.5 受控修改能力加固版
```

本轮完成后，系统能力从：

```text
能安全分析
能受控修改
```

升级为：

```text
能在修改后自动执行安全测试验证
能保留测试日志与测试报告
能把测试结果接回 change report
```

---

## 二、本轮目标

MVP-03 核心目标：

1. 自动识别项目类型
2. 根据项目类型生成测试命令计划
3. 只允许白名单内的安全命令执行
4. 记录 stdout / stderr / exit_code / duration
5. 处理 required / optional 命令结果
6. 生成 Markdown / JSON 测试报告
7. 支持独立 `--mode test`
8. 支持 `apply-change --run-tests`
9. 将测试结果写入 change report

---

## 三、本轮实现内容

### 1. 新增数据模型

新增文件：

```text
app/core/models/test_models.py
```

新增模型：

- `ProjectType`
- `TestCommand`
- `TestPlan`
- `TestCommandResult`
- `TestRunResult`
- `ProjectDetectionResult`
- `TestPipelineResult`

这些模型用于承载项目识别、测试计划、测试执行结果、测试报告输出。

### 2. 新增项目类型识别模块

新增目录：

```text
app/modules/project_detector/
```

支持识别：

- Python 项目
- .NET 项目
- Node 项目
- SQL 项目

识别依据包括：

- `pyproject.toml`
- `requirements.txt`
- `tests/`
- `*.py`
- `*.sln`
- `*.csproj`
- `Program.cs`
- `package.json`
- `*.ts`
- `*.js`
- `migrations/`
- `*.sql`

若无法识别，则输出 `uncertainties`，而不是静默继续。

### 3. 新增测试命令规划模块

新增目录：

```text
app/modules/test_planner/
```

支持生成的安全命令包括：

- `python -m pytest -v`
- `python -m ruff check .`
- `dotnet build`
- `dotnet test`
- `npm test`
- `npm run lint`
- `npm run typecheck`

SQL 项目当前阶段不执行数据库命令，只输出 warning。

同时支持手动传入：

```text
--test-command
```

但手动命令仍必须通过白名单校验。

### 4. 新增命令安全校验工具

新增文件：

```text
app/tools/command_guard.py
```

主要职责：

- 校验命令是否在允许清单内
- 拒绝危险命令
- 拒绝 shell 链式命令
- 拒绝重定向与管道
- 拒绝项目路径外脚本

拦截示例：

- `rm -rf`
- `Remove-Item -Recurse`
- `DROP TABLE`
- `dotnet publish`
- `npm publish`
- `&&`
- `||`
- `|`
- `>`

### 5. 新增安全进程执行工具

新增文件：

```text
app/tools/process_runner.py
```

实现内容：

- 使用 `subprocess.run(..., shell=False)`
- 支持 timeout
- 保存 stdout / stderr 完整日志
- 提供预览摘要
- 返回结构化 `TestCommandResult`

日志输出路径：

```text
outputs/test-logs/<timestamp>/
```

### 6. 新增测试运行模块

新增目录：

```text
app/modules/test_runner/
```

实现内容：

- 接收 `TestPlan`
- 调用 `command_guard`
- 调用 `process_runner`
- 聚合 `TestRunResult`

执行规则：

- `required=True` 失败则整体失败
- `required=False` 失败只记 warning

### 7. 新增测试报告模块

新增目录：

```text
app/modules/test_report_builder/
```

输出：

- `outputs/reports/test-report-<timestamp>.md`
- `outputs/json/test-report-<timestamp>.json`

报告内容包括：

- 项目路径
- 项目识别结果
- 测试命令计划
- 命令执行结果
- 通过/失败汇总
- warnings
- errors
- uncertainties

### 8. 新增测试验证 Pipeline

新增文件：

```text
app/pipelines/test_pipeline.py
```

链路如下：

```text
project_path
  -> project_detector
  -> test_planner
  -> test_runner
  -> test_report_builder
  -> TestPipelineResult
```

### 9. CLI 接入测试模式

修改文件：

```text
app/cli.py
```

新增参数：

- `--mode test`
- `--run-tests`
- `--skip-tests`
- `--test-timeout`
- `--test-command`

支持用法一：独立测试验证

```bash
python -m app.cli ^
  --project-path "E:\learning\project\AutoCodingEngineer" ^
  --mode test
```

支持用法二：应用修改后自动测试

```bash
python -m app.cli ^
  --project-path "E:\learning\project\AutoCodingEngineer\tests\fixtures\sample_repo" ^
  --task "修复上传接口中 IOT 表成功但 testMod 表缺失的问题" ^
  --mode apply-change ^
  --apply ^
  --yes ^
  --run-tests
```

### 10. Change Pipeline 接入测试验证

修改文件：

```text
app/pipelines/change_pipeline.py
app/modules/change_report_builder/service.py
```

实现内容：

- `apply-change --run-tests` 时触发 `test_pipeline`
- 将测试结果写入 `change_report`
- 记录：
  - 是否执行测试
  - 是否通过
  - test report Markdown 路径
  - test report JSON 路径

---

## 四、新增文件清单

```text
app/core/models/test_models.py
app/modules/project_detector/__init__.py
app/modules/project_detector/service.py
app/modules/test_planner/__init__.py
app/modules/test_planner/service.py
app/modules/test_report_builder/__init__.py
app/modules/test_report_builder/service.py
app/modules/test_runner/__init__.py
app/modules/test_runner/service.py
app/pipelines/test_pipeline.py
app/tools/command_guard.py
app/tools/process_runner.py
docs/cards/2026-06-30-mvp-03-test-verification-card.md
docs/superpowers/plans/2026-06-30-mvp-03-test-verification.md
tests/modules/test_cli_test_modes.py
tests/modules/test_command_guard.py
tests/modules/test_process_runner.py
tests/modules/test_project_detector.py
tests/modules/test_test_planner.py
tests/modules/test_test_report_builder.py
tests/modules/test_test_runner.py
tests/pipelines/test_test_pipeline.py
```

---

## 五、修改文件清单

```text
README.md
app/cli.py
app/modules/change_report_builder/service.py
app/pipelines/change_pipeline.py
tests/pipelines/test_change_pipeline.py
```

---

## 六、验证结果

本轮已完成验证：

- `D:\python312\python.exe -m pytest -v`
- `D:\python312\python.exe -m ruff check .`
- `D:\python312\python.exe -m app.cli --project-path E:/learning/project/AutoCodingEngineer --mode test --test-command "python -m pytest -v"`

验证结果：

```text
pytest: 63 passed
ruff: All checks passed
CLI smoke test: success
```

---

## 七、当前边界

本轮明确不做：

1. 不自动修复失败测试
2. 不自动生成复杂测试用例
3. 不执行数据库迁移
4. 不执行部署命令
5. 不执行发布命令
6. 不连接生产数据库
7. 不自动回滚代码

---

## 八、阶段结论

`AutoCodingEngineer` 已经从：

```text
能安全地分析与修改代码
```

推进到：

```text
能在修改后自动执行受控测试验证
能保留测试证据
能将测试结果回写到最终修改报告
```

这为后续继续演进“自动修复后再验证”能力打下了稳定基础。
