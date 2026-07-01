"""Derive decisions, confirmations, risks, and next actions from a TaskRun."""

from __future__ import annotations

from datetime import datetime
from uuid import uuid4

from app.core.models.full_task_models import FullTaskResult
from app.core.models.task_run_models import (
    ConfirmationRecord,
    DecisionRecord,
    ManualReviewItem,
    RiskAuditRecord,
    TaskRun,
)


class ExecutionAuditBuilderService:
    """Build structured audit records without touching stage internals."""

    def build(
        self,
        task_run: TaskRun,
        result: FullTaskResult,
        full_result_payload: dict[str, object] | None = None,
    ) -> TaskRun:
        payload = full_result_payload or {}
        task_run.decisions = self._build_decisions(task_run)
        task_run.confirmations = self._build_confirmations(result, payload)
        task_run.risk_audits = self._build_risks(payload)
        task_run.manual_review_items = self._merge_manual_reviews(
            task_run.manual_review_items,
            payload,
        )
        task_run.next_actions = self._build_next_actions(task_run, payload)
        return task_run

    def _build_decisions(self, task_run: TaskRun) -> list[DecisionRecord]:
        decisions: list[DecisionRecord] = []
        created_at = datetime.now().isoformat()
        for stage in task_run.stages:
            if stage.status not in {"blocked", "failed", "skipped"}:
                continue
            decisions.append(
                DecisionRecord(
                    decision_id=f"decision-{uuid4().hex[:8]}",
                    stage=stage.name,
                    decision=f"{stage.name} {stage.status}",
                    reason=stage.blocked_reason or stage.skipped_reason or stage.summary,
                    inputs=[],
                    outcome=stage.summary,
                    created_at=created_at,
                )
            )
        return decisions

    def _build_confirmations(
        self,
        result: FullTaskResult,
        payload: dict[str, object],
    ) -> list[ConfirmationRecord]:
        records: list[ConfirmationRecord] = []
        patch_summary = payload.get("patch_summary", {}) if payload else {}
        if result.patch_status.status == "blocked" and self._contains_text(
            result.patch_status.errors,
            "--patch-yes",
            "patch-yes",
        ):
            records.append(
                ConfirmationRecord(
                    action="patch apply",
                    required=True,
                    provided=False,
                    flag_name="--patch-yes",
                    outcome="Patch apply was blocked until explicit confirmation is provided.",
                    stage="patch",
                )
            )
        elif patch_summary.get("applied"):
            records.append(
                ConfirmationRecord(
                    action="patch apply",
                    required=True,
                    provided=True,
                    flag_name="--patch-yes",
                    outcome="Patch apply executed with explicit confirmation.",
                    stage="patch",
                )
            )
        if result.git_status.status == "blocked" and self._contains_text(
            result.git_status.errors,
            "--git-yes",
            "git stage requires",
        ):
            records.append(
                ConfirmationRecord(
                    action="git commit",
                    required=True,
                    provided=False,
                    flag_name="--git-yes",
                    outcome="Git workflow remained blocked until explicit git confirmation.",
                    stage="git-workflow",
                )
            )
        if result.repair_status.status in {"skipped", "blocked"} and self._contains_text(
            result.repair_status.warnings + result.repair_status.errors,
            "--repair-on-fail",
            "--repair-yes",
            "repair execution requires",
        ):
            records.append(
                ConfirmationRecord(
                    action="repair apply",
                    required=True,
                    provided=False,
                    flag_name="--repair-yes",
                    outcome=(
                        "Repair apply did not run because explicit repair "
                        "confirmation was missing."
                    ),
                    stage="repair-loop",
                )
            )
        return records

    def _build_risks(self, payload: dict[str, object]) -> list[RiskAuditRecord]:
        risks: list[RiskAuditRecord] = []
        analysis_summary = payload.get("analysis_summary", {}) if payload else {}
        change_plan_summary = payload.get("change_plan_summary", {}) if payload else {}
        patch_summary = payload.get("patch_summary", {}) if payload else {}
        if analysis_summary.get("risk_reasons"):
            level = "high" if any(
                "high" in str(item).lower() for item in analysis_summary.get("risk_reasons", [])
            ) else "medium"
            for reason in analysis_summary.get("risk_reasons", []):
                risks.append(
                    RiskAuditRecord(
                        stage="analysis",
                        risk_level=level,
                        risk_reason=str(reason),
                        affected_files=analysis_summary.get("related_files", []),
                        mitigation="Review related files before execution.",
                    )
                )
        if change_plan_summary.get("global_risk_level"):
            risks.append(
                RiskAuditRecord(
                    stage="change-plan",
                    risk_level=str(change_plan_summary.get("global_risk_level")),
                    risk_reason="ChangePlan global risk level assessment.",
                    affected_files=change_plan_summary.get("allowed_files", []),
                    mitigation="Respect ChangePlan boundaries and manual review items.",
                )
            )
        if patch_summary.get("blocked_files"):
            risks.append(
                RiskAuditRecord(
                    stage="patch",
                    risk_level="high",
                    risk_reason="Patch attempted to touch blocked files.",
                    affected_files=patch_summary.get("blocked_files", []),
                    mitigation="Adjust patch scope or update the ChangePlan before retrying.",
                )
            )
        return risks

    def _merge_manual_reviews(
        self,
        existing: list[ManualReviewItem],
        payload: dict[str, object],
    ) -> list[ManualReviewItem]:
        change_plan_summary = payload.get("change_plan_summary", {}) if payload else {}
        if not change_plan_summary.get("manual_review_required"):
            return existing
        items = list(existing)
        existing_keys = {(item.stage, item.reason) for item in items}
        for reason in change_plan_summary.get("manual_review_reasons", []) or [
            "Manual review required."
        ]:
            key = ("change-plan", reason)
            if key in existing_keys:
                continue
            items.append(
                ManualReviewItem(
                    stage="change-plan",
                    reason=str(reason),
                    related_files=change_plan_summary.get("allowed_files", []),
                    required_before="patch apply",
                    severity=(
                        "high"
                        if change_plan_summary.get("global_risk_level") == "high"
                        else "medium"
                    ),
                )
            )
        return items

    def _build_next_actions(
        self,
        task_run: TaskRun,
        payload: dict[str, object],
    ) -> list[str]:
        actions: list[str] = []
        for stage in task_run.stages:
            if stage.status == "blocked":
                actions.append(
                    f"Resolve {stage.name} block: {stage.blocked_reason or stage.summary}"
                )
            if stage.name == "test" and stage.status == "failed":
                test_summary = payload.get("test_summary", {}) if payload else {}
                actions.append(
                    "Inspect the test report and log index before retrying the task."
                )
                if test_summary.get("log_index_path"):
                    actions.append(f"Review test logs at {test_summary['log_index_path']}.")
            if stage.name == "repair-loop" and stage.status == "skipped":
                actions.append(
                    "Re-run with --repair-on-fail if you want automatic repair attempts."
                )
        return self._dedupe(actions)

    def _contains_text(self, items: list[str], *needles: str) -> bool:
        joined = " ".join(items).lower()
        return any(needle.lower() in joined for needle in needles)

    def _dedupe(self, items: list[str]) -> list[str]:
        deduped: list[str] = []
        seen: set[str] = set()
        for item in items:
            if item and item not in seen:
                deduped.append(item)
                seen.add(item)
        return deduped
