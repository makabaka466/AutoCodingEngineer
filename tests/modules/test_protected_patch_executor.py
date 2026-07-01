from __future__ import annotations

import textwrap
from pathlib import Path

from app.core.models.change_plan_models import ChangePlan, PatchExecutionRequest
from app.modules.protected_patch_executor.service import ProtectedPatchExecutorService


def _patch_for_demo(before: str = "old", after: str = "new") -> str:
    return textwrap.dedent(
        f"""\
        diff --git a/src/demo.py b/src/demo.py
        index 1111111..2222222 100644
        --- a/src/demo.py
        +++ b/src/demo.py
        @@ -1 +1 @@
        -{before}
        +{after}
        """
    )


def _change_plan(tmp_path: Path) -> ChangePlan:
    return ChangePlan(
        task_id="plan-demo",
        task_description="Fix demo bug",
        repo_path=str(tmp_path),
        summary="demo",
        allowed_files=["src/demo.py"],
        protected_files=[],
        max_changed_files=2,
        max_diff_lines=20,
        requires_tests=True,
    )


def test_protected_patch_executor_dry_run_does_not_write_file(tmp_path: Path) -> None:
    repo_path = tmp_path / "repo"
    target = repo_path / "src" / "demo.py"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text("old\n", encoding="utf-8")
    result = ProtectedPatchExecutorService(tmp_path / "outputs").execute(
        PatchExecutionRequest(
            repo_path=str(repo_path),
            change_plan=_change_plan(repo_path),
            patch_content=_patch_for_demo(),
            dry_run=True,
        )
    )

    assert result.status == "dry_run"
    assert target.read_text(encoding="utf-8") == "old\n"


def test_protected_patch_executor_blocks_without_yes_and_on_protected_file(tmp_path: Path) -> None:
    repo_path = tmp_path / "repo"
    target = repo_path / "src" / "demo.py"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text("old\n", encoding="utf-8")
    plan = _change_plan(repo_path)
    plan.protected_files = ["src/demo.py"]
    result = ProtectedPatchExecutorService(tmp_path / "outputs").execute(
        PatchExecutionRequest(
            repo_path=str(repo_path),
            change_plan=plan,
            patch_content=_patch_for_demo(),
            dry_run=False,
            apply=True,
            yes=False,
        )
    )

    assert result.status == "blocked"
    assert result.validation_errors


def test_protected_patch_executor_blocks_when_diff_limit_exceeded(tmp_path: Path) -> None:
    repo_path = tmp_path / "repo"
    target = repo_path / "src" / "demo.py"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text("old\n", encoding="utf-8")
    plan = _change_plan(repo_path)
    plan.max_diff_lines = 1
    patch = _patch_for_demo(before="old\n-line2", after="new\n+line2")
    result = ProtectedPatchExecutorService(tmp_path / "outputs").execute(
        PatchExecutionRequest(
            repo_path=str(repo_path),
            change_plan=plan,
            patch_content=patch,
            dry_run=False,
            apply=True,
            yes=True,
        )
    )

    assert result.status == "blocked"


def test_protected_patch_executor_apply_success_creates_backup(tmp_path: Path) -> None:
    repo_path = tmp_path / "repo"
    target = repo_path / "src" / "demo.py"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text("old\n", encoding="utf-8")
    result = ProtectedPatchExecutorService(tmp_path / "outputs").execute(
        PatchExecutionRequest(
            repo_path=str(repo_path),
            change_plan=_change_plan(repo_path),
            patch_content=_patch_for_demo(),
            dry_run=False,
            apply=True,
            yes=True,
        )
    )

    assert result.status == "success"
    assert result.applied is True
    assert result.backups
    assert target.read_text(encoding="utf-8") == "new\n"


def test_protected_patch_executor_auto_rolls_back_on_apply_failure(
    tmp_path: Path,
    monkeypatch,
) -> None:
    repo_path = tmp_path / "repo"
    target = repo_path / "src" / "demo.py"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text("old\n", encoding="utf-8")
    service = ProtectedPatchExecutorService(tmp_path / "outputs")

    def fail_apply(repo_path: Path, patch_content: str) -> None:
        target.write_text("new\n", encoding="utf-8")
        raise ValueError("boom")

    monkeypatch.setattr(service, "_apply_patch_file", fail_apply)
    result = service.execute(
        PatchExecutionRequest(
            repo_path=str(repo_path),
            change_plan=_change_plan(repo_path),
            patch_content=_patch_for_demo(),
            dry_run=False,
            apply=True,
            yes=True,
            auto_rollback_on_fail=True,
        )
    )

    assert result.rollback_performed is True
    assert target.read_text(encoding="utf-8") == "old\n"
