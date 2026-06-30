# 开发卡片：AutoCodingEngineer MVP-04 失败分析与自动修复循环模块

## 一、版本信息
- 项目：`AutoCodingEngineer`
- 当前开发分支：`codex/mvp-04-failure-analysis-repair-loop`
- 本轮目标：在既有“分析 -> 受控修改 -> 测试验证”链路基础上，补上失败分析与有限轮次修复循环能力。

当前已完成基础：
```text
MVP-01.5：分析能力加固
MVP-02：受控代码修改
MVP-02.5：受控修改能力加固
MVP-03：自动测试验证
MVP-03.5：测试验证加固 + 本地 LLM 需求分析增强
```

本轮完成后，系统能力从：
```text
能分析代码
能生成受控修改
能执行测试验证
```

升级为：
```text
能读取失败证据
能分析失败原因
能判断是否允许自动修复
能生成 RepairPlan
能在低风险前提下进入 repair-loop
能输出 repair-loop 报告
```

---

## 二、本轮目标
MVP-04 的核心目标：
1. 从 test report / change report / analysis report 构造失败上下文。
2. 基于失败分类生成结构化 `FailureAnalysis`。
3. 判断失败是否允许自动修复。
4. 生成结构化 `RepairPlan`。
5. 新增独立 `RepairLoopPipeline`，保持低耦合设计。
6. 支持 CLI `--mode repair-loop`。
7. 支持 `apply-change --run-tests --repair-on-fail`。
8. 默认继续保持保守策略：不明确时仅给建议，不自动修复。

---

## 三、本轮实现内容

### 1. 新增 Repair 数据模型
新增文件：
```text
app/core/models/repair_models.py
```

新增模型：
- `FailureContext`
- `FailureAnalysis`
- `RepairAction`
- `RepairPlan`
- `RepairRoundResult`
- `RepairLoopResult`
- `ReportLoaderResult`

这些模型用于承载 repair-loop 全流程的输入、分析、规划、轮次结果与最终报告结果。

### 2. 新增 Report Loader
新增文件：
```text
app/tools/report_loader.py
```

实现内容：
- 安全读取 test / change / analysis report JSON
- 校验文件是否存在
- 捕获 JSON 解析错误
- 失败时返回结构化错误，而不是直接抛异常崩溃

### 3. 新增 Failure Analyzer
新增文件：
```text
app/modules/failure_analyzer/__init__.py
app/modules/failure_analyzer/prompt.py
app/modules/failure_analyzer/service.py
```

实现内容：
- 基于 `failure_category` 做规则分析
- 当前支持：
  - `guard_blocked`
  - `command_not_found`
  - `timeout`
  - `lint_failed`
  - `build_failed`
  - `test_failed`
  - `unknown_error`
- 输出 `FailureAnalysis`
- 支持可选 LLM 增强失败分析
- 当 LLM 输出非法 JSON 或请求失败时，自动 fallback 到规则分析

### 4. 新增 Repair Planner
新增文件：
```text
app/modules/repair_planner/__init__.py
app/modules/repair_planner/service.py
```

实现内容：
- 接收 `FailureAnalysis`
- 判断是否允许自动修复
- 针对以下情形阻断修复：
  - `can_auto_repair = false`
  - 达到 `max_repair_rounds`
  - `diff_guard` 未通过
  - 涉及 `blocked` protected 文件
  - 涉及 `high` protected 文件
- 在低风险 `lint_failed` / `build_failed` / 少量 `test_failed` 场景下生成 `RepairPlan`

### 5. 新增 Repair Report Builder
新增文件：
```text
app/modules/repair_report_builder/__init__.py
app/modules/repair_report_builder/service.py
```

输出：
```text
outputs/reports/repair-loop-report-<timestamp>.md
outputs/json/repair-loop-report-<timestamp>.json
```

报告包含：
- 任务概览
- 最终状态
- 最大轮次与实际轮次
- 每轮失败分析
- 每轮修复计划
- 每轮是否应用补丁
- 每轮是否通过测试

### 6. 新增独立 RepairLoopPipeline
新增文件：
```text
app/pipelines/repair_loop_pipeline.py
```

实现内容：
- 从已有 test report / change report / analysis report 构造 `FailureContext`
- 调用 `FailureAnalyzer`
- 调用 `RepairPlanner`
- 生成 repair-loop 结果
- 输出 repair-loop 报告

当前阶段能力边界：
- 已打通 dry-run / blocked / manual_required 路径
- 当前以保守分析和报告生成优先
- 暂未放开复杂多轮自动补丁修复

### 7. CLI 与 ChangePipeline 接入
修改文件：
```text
app/cli.py
app/pipelines/change_pipeline.py
```

新增 CLI 参数：
- `--mode repair-loop`
- `--repair-on-fail`
- `--max-repair-rounds`
- `--repair-dry-run`
- `--test-report`
- `--change-report`
- `--analysis-report`

实现内容：
- 支持基于已有失败报告运行独立 repair-loop
- 支持 `apply-change --run-tests --repair-on-fail`
- 当 apply-change 后测试失败时，自动进入 repair-loop 分析流程

### 8. README 与示例文档更新
新增文件：
```text
docs/examples/repair-loop-scenarios.md
```

修改文件：
```text
README.md
```

实现内容：
- 增加 `repair-loop` 使用说明
- 增加 `repair-on-fail` 场景说明
- 增加可选 LLM 边界说明

### 9. 测试卫生修复
修改文件：
```text
tests/pipelines/test_change_pipeline.py
tests/fixtures/sample_repo/README.md
tests/fixtures/sample_repo/src/upload_service.py
```

实现内容：
- 将会写入文件的 change pipeline 测试改为在临时副本上运行
- 避免测试直接污染仓库内 fixture 文件
- 保持工作区更干净、测试副作用更可控

---

## 四、新增文件清单
```text
app/core/models/repair_models.py
app/modules/failure_analyzer/__init__.py
app/modules/failure_analyzer/prompt.py
app/modules/failure_analyzer/service.py
app/modules/repair_planner/__init__.py
app/modules/repair_planner/service.py
app/modules/repair_report_builder/__init__.py
app/modules/repair_report_builder/service.py
app/pipelines/repair_loop_pipeline.py
app/tools/report_loader.py
docs/cards/2026-06-30-mvp-04-failure-analysis-repair-loop-card.md
docs/examples/repair-loop-scenarios.md
docs/superpowers/plans/2026-06-30-mvp-04-failure-analysis-repair-loop.md
tests/modules/test_cli_repair_modes.py
tests/modules/test_failure_analyzer.py
tests/modules/test_repair_planner.py
tests/modules/test_repair_report_builder.py
tests/pipelines/test_repair_loop_pipeline.py
tests/tools/test_repair_models.py
tests/tools/test_report_loader.py
```

---

## 五、修改文件清单
```text
README.md
app/cli.py
app/pipelines/change_pipeline.py
tests/fixtures/sample_repo/README.md
tests/fixtures/sample_repo/src/upload_service.py
tests/modules/test_cli.py
tests/modules/test_cli_test_modes.py
tests/pipelines/test_change_pipeline.py
```

---

## 六、验证结果
本轮已完成验证：

- `D:\python312\python.exe -m pytest -v`
- `D:\python312\python.exe -m ruff check .`

验证结果：
```text
pytest: 98 passed
ruff: All checks passed
```

---

## 七、当前边界
本轮明确不做：
1. 不做无限自动修复循环。
2. 不做复杂 LLM Patch 自动生成。
3. 不让 LLM 直接修改代码。
4. 不让 LLM 直接执行命令。
5. 不绕过 patch_validator / diff_guard / protected rules / test pipeline。
6. 不自动 commit。
7. 不自动创建 PR。
8. 不自动部署。

---

## 八、阶段结论
`AutoCodingEngineer` 当前已经从：

```text
能分析
能受控修改
能测试验证
```

推进到：

```text
能在验证失败后读取失败证据
能生成结构化失败分析
能判断是否允许自动修复
能生成 repair-loop 计划与报告
能在低耦合架构下接入 repair-loop
```

这为后续继续演进以下方向打下基础：
1. 更完整的多轮自动修复闭环。
2. 更细粒度的低风险修复策略。
3. Repair-loop 与 patch/apply/test 的进一步串联。
4. 更强的本地模型失败分析增强能力。
