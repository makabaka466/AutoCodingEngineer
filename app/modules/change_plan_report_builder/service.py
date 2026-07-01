"""Build Markdown and JSON reports for standardized change plans."""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

from app.core.models.change_plan_models import (
    ChangePlan,
    ChangePlanReport,
    ChangePlanValidationResult,
)


class ChangePlanReportBuilderService:
    """Write standardized change plan reports for review before execution."""

    def __init__(self, output_root: Path | None = None) -> None:
        self.output_root = output_root or Path("outputs")

    def build(
        self,
        plan: ChangePlan,
        validation: ChangePlanValidationResult,
    ) -> ChangePlanReport:
        reports_dir = self.output_root / "reports"
        json_dir = self.output_root / "json"
        reports_dir.mkdir(parents=True, exist_ok=True)
        json_dir.mkdir(parents=True, exist_ok=True)

        stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        markdown_path = reports_dir / f"change-plan-report-{stamp}.md"
        json_path = json_dir / f"change-plan-report-{stamp}.json"
        payload = {
            "plan": plan.model_dump(mode="json"),
            "validation": validation.model_dump(mode="json"),
        }
        json_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        markdown_path.write_text(self._render_markdown(plan, validation), encoding="utf-8")
        return ChangePlanReport(
            plan=plan,
            validation=validation,
            report_path=str(markdown_path),
            json_path=str(json_path),
        )

    def _render_markdown(
        self,
        plan: ChangePlan,
        validation: ChangePlanValidationResult,
    ) -> str:
        def render_list(items: list[str]) -> str:
            return "\n".join(f"- {item}" for item in items) if items else "- none"

        target_rows = "\n".join(
            "| {path} | {intent} | {risk} | {confidence} | {review} | {reason} |".format(
                path=target.path,
                intent=target.edit_intent,
                risk=target.risk_level,
                confidence=target.confidence,
                review=target.manual_review_required,
                reason=target.reason,
            )
            for target in plan.targets
        ) or "| none | none | none | 0.0 | False | none |"
        symbol_sections = "\n".join(
            (
                f"### {target.path}\n"
                f"- target_symbols: {', '.join(target.target_symbols) or 'none'}\n"
                f"- evidence:\n{render_list(target.evidence)}"
            )
            for target in plan.targets
        ) or "### none\n- target_symbols: none\n- evidence:\n- none"
        operation_lines = [
            f"{target.path}: {', '.join(target.allowed_operations) or 'none'}"
            for target in plan.targets
        ]
        target_test_lines = [
            f"{target.path}: {', '.join(target.test_suggestions) or 'none'}"
            for target in plan.targets
        ]
        rollback_lines = [
            f"{target.path}: {target.rollback_hint or 'restore from backup'}"
            for target in plan.targets
        ]
        return (
            "# Change Plan Report\n\n"
            "## 1. 计划概览\n"
            f"- plan_id: {plan.plan_id}\n"
            f"- task_id: {plan.task_id}\n"
            f"- 仓库路径: {plan.repo_path}\n"
            f"- 任务类型: {plan.task_type}\n"
            f"- 全局风险等级: {plan.global_risk_level}\n"
            f"- 是否 blocked: {validation.blocked}\n"
            f"- 是否需要人工确认: {validation.manual_review_required}\n\n"
            "## 2. 任务摘要\n"
            f"- task_description: {plan.task_description}\n"
            f"- summary: {plan.summary}\n"
            f"- task_type_reason: {plan.task_type_reason}\n\n"
            "## 3. 修改目标\n"
            "| 文件 | 修改意图 | 风险等级 | 置信度 | 是否人工确认 | 选择原因 |\n"
            "| --- | --- | --- | --- | --- | --- |\n"
            f"{target_rows}\n\n"
            "## 4. 目标符号\n"
            f"{symbol_sections}\n\n"
            "## 5. 允许修改范围\n"
            f"- allowed_files:\n{render_list(plan.allowed_files)}\n"
            f"- allowed_operations:\n{render_list(operation_lines)}\n\n"
            "## 6. 保护范围\n"
            f"- protected_files:\n{render_list(plan.protected_files)}\n"
            f"- manual_review_reasons:\n{render_list(plan.manual_review_reasons)}\n\n"
            "## 7. 测试建议\n"
            f"- test_commands:\n{render_list(plan.test_commands)}\n"
            f"- target-level test_suggestions:\n{render_list(target_test_lines)}\n\n"
            "## 8. 回滚策略\n"
            f"- rollback_strategy: {plan.rollback_strategy}\n"
            f"- target-level rollback_hint:\n{render_list(rollback_lines)}\n\n"
            "## 9. 校验结果\n"
            f"- valid: {validation.valid}\n"
            f"- blocked: {validation.blocked}\n"
            f"- warnings:\n{render_list(validation.warnings)}\n"
            f"- errors:\n{render_list(validation.errors)}\n\n"
            "## 10. 下一步建议\n"
            f"- 是否可以进入 patch dry-run: {validation.valid}\n"
            f"- 是否需要人工确认: {validation.manual_review_required}\n"
            f"- 是否建议先补测试: {plan.requires_tests}\n"
        )
