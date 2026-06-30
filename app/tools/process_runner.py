"""Safe subprocess execution for test verification."""

import json
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

from app.core.models.test_models import TestCommand, TestCommandResult
from app.tools.command_guard import CommandGuard


class ProcessRunner:
    """Run validated commands without shell expansion."""

    def __init__(self, project_path: Path, preview_limit: int = 4000) -> None:
        self.project_path = project_path.resolve()
        self.preview_limit = preview_limit
        self.command_guard = CommandGuard(self.project_path)

    def run(self, command: TestCommand) -> TestCommandResult:
        cwd = Path(command.cwd).resolve()
        logs_dir = (
            self.project_path
            / "outputs"
            / "test-logs"
            / datetime.now().strftime("%Y%m%d-%H%M%S")
        )
        logs_dir.mkdir(parents=True, exist_ok=True)
        stdout_path = logs_dir / f"{command.name}-stdout.log"
        stderr_path = logs_dir / f"{command.name}-stderr.log"
        index_path = logs_dir / "index.json"

        validation = self.command_guard.validate(command.command, cwd=cwd)
        if not validation.allowed:
            result = TestCommandResult(
                name=command.name,
                command=command.command,
                cwd=str(cwd),
                exit_code=1,
                passed=False,
                duration_seconds=0.0,
                stdout_path=str(stdout_path),
                stderr_path=str(stderr_path),
                log_index_path=str(index_path),
                error_message="; ".join(validation.errors),
                stderr_preview="; ".join(validation.errors)[: self.preview_limit],
                failure_category="guard_blocked",
                failure_summary="Command rejected by command guard.",
            )
            stdout_path.write_text("", encoding="utf-8")
            stderr_path.write_text(result.stderr_preview, encoding="utf-8")
            self._write_log_index(index_path, cwd, [result])
            return result

        executable_command = command.command[:]
        if executable_command and executable_command[0] == "python":
            executable_command[0] = sys.executable

        started = time.perf_counter()
        try:
            completed = subprocess.run(
                executable_command,
                cwd=cwd,
                capture_output=True,
                text=True,
                timeout=command.timeout_seconds,
                shell=False,
            )
            duration = time.perf_counter() - started
            stdout_path.write_text(completed.stdout, encoding="utf-8")
            stderr_path.write_text(completed.stderr, encoding="utf-8")
            result = TestCommandResult(
                name=command.name,
                command=command.command,
                cwd=str(cwd),
                exit_code=completed.returncode,
                passed=completed.returncode == 0,
                duration_seconds=duration,
                stdout_path=str(stdout_path),
                stderr_path=str(stderr_path),
                log_index_path=str(index_path),
                stdout_preview=completed.stdout[: self.preview_limit],
                stderr_preview=completed.stderr[: self.preview_limit],
                failure_category=self._categorize_result(command.name, completed.returncode, False),
                failure_summary=self._build_failure_summary(
                    command.name,
                    completed.returncode,
                    False,
                ),
            )
            self._write_log_index(index_path, cwd, [result])
            return result
        except FileNotFoundError as exc:
            duration = time.perf_counter() - started
            result = TestCommandResult(
                name=command.name,
                command=command.command,
                cwd=str(cwd),
                exit_code=127,
                passed=False,
                duration_seconds=duration,
                stdout_path=str(stdout_path),
                stderr_path=str(stderr_path),
                log_index_path=str(index_path),
                error_message=str(exc),
                stderr_preview=str(exc)[: self.preview_limit],
                failure_category="command_not_found",
                failure_summary="Executable was not found.",
            )
            stdout_path.write_text("", encoding="utf-8")
            stderr_path.write_text(result.stderr_preview, encoding="utf-8")
            self._write_log_index(index_path, cwd, [result])
            return result
        except subprocess.TimeoutExpired as exc:
            duration = time.perf_counter() - started
            stdout_text = exc.stdout or ""
            stderr_text = exc.stderr or ""
            stdout_path.write_text(stdout_text, encoding="utf-8")
            stderr_path.write_text(stderr_text, encoding="utf-8")
            result = TestCommandResult(
                name=command.name,
                command=command.command,
                cwd=str(cwd),
                exit_code=124,
                passed=False,
                duration_seconds=duration,
                stdout_path=str(stdout_path),
                stderr_path=str(stderr_path),
                log_index_path=str(index_path),
                stdout_preview=stdout_text[: self.preview_limit],
                stderr_preview=stderr_text[: self.preview_limit],
                timed_out=True,
                error_message=f"Command timed out after {command.timeout_seconds} seconds.",
                failure_category="timeout",
                failure_summary="Command execution timed out.",
            )
            self._write_log_index(index_path, cwd, [result])
            return result

    def _write_log_index(
        self,
        index_path: Path,
        project_path: Path,
        results: list[TestCommandResult],
    ) -> None:
        payload = {
            "run_id": index_path.parent.name,
            "project_path": str(project_path),
            "commands": [
                {
                    "name": item.name,
                    "stdout_path": item.stdout_path,
                    "stderr_path": item.stderr_path,
                    "exit_code": item.exit_code,
                    "passed": item.passed,
                    "duration_seconds": item.duration_seconds,
                }
                for item in results
            ],
        }
        index_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")

    def _categorize_result(self, command_name: str, exit_code: int, timed_out: bool) -> str | None:
        if exit_code == 0:
            return None
        if timed_out:
            return "timeout"
        lowered = command_name.lower()
        if "pytest" in lowered or "test" == lowered:
            return "test_failed"
        if "ruff" in lowered or "lint" in lowered:
            return "lint_failed"
        if "build" in lowered:
            return "build_failed"
        return "unknown_error"

    def _build_failure_summary(
        self,
        command_name: str,
        exit_code: int,
        timed_out: bool,
    ) -> str | None:
        category = self._categorize_result(command_name, exit_code, timed_out)
        if category is None:
            return None
        return f"{command_name} failed with category {category}."
