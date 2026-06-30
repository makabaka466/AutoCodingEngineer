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
        validation = self.command_guard.validate(command.command, cwd=cwd)
        if not validation.allowed:
            return TestCommandResult(
                name=command.name,
                command=command.command,
                cwd=str(cwd),
                exit_code=1,
                passed=False,
                duration_seconds=0.0,
                error_message="; ".join(validation.errors),
                stderr_preview="; ".join(validation.errors)[: self.preview_limit],
            )

        logs_dir = (
            self.project_path
            / "outputs"
            / "test-logs"
            / datetime.now().strftime("%Y%m%d-%H%M%S")
        )
        logs_dir.mkdir(parents=True, exist_ok=True)
        stdout_path = logs_dir / f"{command.name}-stdout.log"
        stderr_path = logs_dir / f"{command.name}-stderr.log"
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
            return TestCommandResult(
                name=command.name,
                command=command.command,
                cwd=str(cwd),
                exit_code=completed.returncode,
                passed=completed.returncode == 0,
                duration_seconds=duration,
                stdout_path=str(stdout_path),
                stderr_path=str(stderr_path),
                stdout_preview=completed.stdout[: self.preview_limit],
                stderr_preview=completed.stderr[: self.preview_limit],
            )
        except subprocess.TimeoutExpired as exc:
            duration = time.perf_counter() - started
            stdout_text = exc.stdout or ""
            stderr_text = exc.stderr or ""
            stdout_path.write_text(stdout_text, encoding="utf-8")
            stderr_path.write_text(stderr_text, encoding="utf-8")
            return TestCommandResult(
                name=command.name,
                command=command.command,
                cwd=str(cwd),
                exit_code=124,
                passed=False,
                duration_seconds=duration,
                stdout_path=str(stdout_path),
                stderr_path=str(stderr_path),
                stdout_preview=stdout_text[: self.preview_limit],
                stderr_preview=stderr_text[: self.preview_limit],
                timed_out=True,
                error_message=f"Command timed out after {command.timeout_seconds} seconds.",
            )
