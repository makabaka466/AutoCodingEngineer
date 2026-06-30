"""Whitelist validation for safe test commands."""

from pathlib import Path

from pydantic import BaseModel, Field


class CommandGuardResult(BaseModel):
    """Validation result for a planned command."""

    allowed: bool
    warnings: list[str] = Field(default_factory=list)
    errors: list[str] = Field(default_factory=list)


class CommandGuard:
    """Validate that a command is safe to execute."""

    BLOCKED_TOKENS = {
        "&&",
        "||",
        ";",
        "|",
        ">",
        ">>",
        "<",
        "rm",
        "del",
        "remove-item",
        "drop",
        "truncate",
        "publish",
        "kubectl",
        "terraform",
        "docker",
    }

    ALLOWED_PREFIXES = {
        ("python", "-m", "pytest"),
        ("python", "-m", "ruff", "check"),
        ("dotnet", "build"),
        ("dotnet", "test"),
        ("npm", "test"),
        ("npm", "run", "lint"),
        ("npm", "run", "typecheck"),
    }

    def __init__(self, project_path: Path) -> None:
        self.project_path = project_path.resolve()

    def validate(self, command: list[str], cwd: Path) -> CommandGuardResult:
        errors: list[str] = []

        if not isinstance(command, list) or not command or not all(
            isinstance(item, str) for item in command
        ):
            return CommandGuardResult(
                allowed=False,
                errors=["Command must be a non-empty list[str]."],
            )

        normalized = [item.strip() for item in command]
        lowered_tokens = [item.lower() for item in normalized]

        for token in lowered_tokens:
            if token in self.BLOCKED_TOKENS:
                errors.append(f"Blocked token detected: {token}")
            if "drop table" in token or "drop database" in token or "truncate table" in token:
                errors.append(f"Blocked SQL command detected: {token}")

        if not self._is_allowed_prefix(normalized):
            errors.append("Command is not in the test whitelist.")

        script_path = self._extract_script_path(normalized)
        if script_path is not None:
            resolved_script = (
                script_path if script_path.is_absolute() else (cwd / script_path).resolve()
            )
            try:
                resolved_script.relative_to(self.project_path)
            except ValueError:
                errors.append("Command references a script outside the project path.")

        try:
            cwd.resolve().relative_to(self.project_path)
        except ValueError:
            errors.append("Working directory falls outside the project path.")

        return CommandGuardResult(allowed=not errors, errors=errors)

    def _is_allowed_prefix(self, command: list[str]) -> bool:
        normalized = command[:]
        if normalized:
            executable = Path(normalized[0]).name.lower()
            executable = executable.removesuffix(".exe")
            normalized[0] = executable
        command_tuple = tuple(normalized)
        return any(command_tuple[: len(prefix)] == prefix for prefix in self.ALLOWED_PREFIXES)

    def _extract_script_path(self, command: list[str]) -> Path | None:
        executable = Path(command[0]).name.lower().removesuffix(".exe") if command else ""
        if len(command) >= 2 and executable == "python" and command[1] != "-m":
            return Path(command[1])
        return None
