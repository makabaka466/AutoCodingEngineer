"""Build safe test plans from detected project types."""

import json
from pathlib import Path

import yaml

from app.core.models.test_models import ProjectType, TestCommand, TestPlan
from app.tools.command_guard import CommandGuard

DEFAULT_PROFILE_PATH = Path("config/test_profiles.yaml")


class TestPlannerService:
    """Create test plans from project detection results."""

    __test__ = False

    def __init__(self, profile_path: Path | None = None) -> None:
        self.profile_path = profile_path

    def build(
        self,
        project_path: Path,
        project_types: list[ProjectType],
        manual_commands: list[list[str]] | None = None,
        timeout_seconds: int = 120,
        changed_files: list[str] | None = None,
    ) -> TestPlan:
        guard = CommandGuard(project_path)
        commands: list[TestCommand] = []
        warnings: list[str] = []
        uncertainties: list[str] = []
        changed_files = changed_files or []
        profiles = self._load_profiles()

        if manual_commands:
            for index, command in enumerate(manual_commands, start=1):
                validation = guard.validate(command, cwd=project_path)
                if not validation.allowed:
                    warnings.extend(validation.errors)
                    continue
                commands.append(
                    TestCommand(
                        name=f"manual-{index}",
                        command=command,
                        cwd=str(project_path),
                        reason="User supplied manual test command",
                        timeout_seconds=timeout_seconds,
                    )
                )
            return TestPlan(
                project_types=project_types,
                commands=commands,
                warnings=warnings,
                uncertainties=uncertainties,
            )

        doc_only = self._is_doc_only_change(changed_files)
        for project_type in project_types:
            profile = profiles.get(project_type.language, {})
            profile_commands = profile.get("commands", {})
            profile_warnings = profile.get("warnings", [])
            warnings.extend(profile_warnings)

            required_commands = profile_commands.get("required", [])
            optional_commands = profile_commands.get("optional", [])

            for raw in required_commands:
                command = self._build_command(
                    raw=raw,
                    project_path=project_path,
                    fallback_timeout=timeout_seconds,
                    required=not doc_only,
                )
                if self._should_include_command(project_type, command, project_path):
                    commands.append(command)

            for raw in optional_commands:
                command = self._build_command(
                    raw=raw,
                    project_path=project_path,
                    fallback_timeout=timeout_seconds,
                    required=False,
                )
                if self._should_include_command(project_type, command, project_path):
                    commands.append(command)

        if not commands and not warnings:
            uncertainties.append(
                "No safe test commands could be planned for the detected project types."
            )

        unique_commands: list[TestCommand] = []
        seen: set[tuple[str, ...]] = set()
        for command in commands:
            key = tuple(command.command)
            if key in seen:
                continue
            seen.add(key)
            validation = guard.validate(command.command, cwd=project_path)
            if validation.allowed:
                unique_commands.append(command)
            else:
                warnings.extend(validation.errors)

        return TestPlan(
            project_types=project_types,
            commands=unique_commands,
            warnings=warnings,
            uncertainties=uncertainties,
        )

    def _load_profiles(self) -> dict[str, dict]:
        candidate_paths = []
        if self.profile_path is not None:
            candidate_paths.append(self.profile_path)
        candidate_paths.append(DEFAULT_PROFILE_PATH)

        for path in candidate_paths:
            try:
                if path.exists():
                    payload = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
                    return payload.get("test_profiles", {})
            except Exception:
                continue

        return {
            "python": {
                "commands": {
                    "required": [
                        {
                            "name": "pytest",
                            "command": ["python", "-m", "pytest", "-v"],
                            "timeout_seconds": 120,
                            "reason": "Python project default pytest",
                        }
                    ],
                    "optional": [
                        {
                            "name": "ruff",
                            "command": ["python", "-m", "ruff", "check", "."],
                            "timeout_seconds": 120,
                            "reason": "Python project optional ruff",
                        }
                    ],
                }
            },
            "dotnet": {
                "commands": {
                    "required": [
                        {
                            "name": "dotnet-build",
                            "command": ["dotnet", "build"],
                            "timeout_seconds": 180,
                            "reason": ".NET project default build",
                        }
                    ],
                    "optional": [
                        {
                            "name": "dotnet-test",
                            "command": ["dotnet", "test"],
                            "timeout_seconds": 240,
                            "reason": ".NET project optional test",
                        }
                    ],
                }
            },
            "node": {
                "commands": {
                    "required": [
                        {
                            "name": "npm-test",
                            "command": ["npm", "test"],
                            "timeout_seconds": 180,
                            "reason": "Node project default test",
                        }
                    ],
                    "optional": [
                        {
                            "name": "npm-lint",
                            "command": ["npm", "run", "lint"],
                            "timeout_seconds": 120,
                            "reason": "Node project optional lint",
                        },
                        {
                            "name": "npm-typecheck",
                            "command": ["npm", "run", "typecheck"],
                            "timeout_seconds": 120,
                            "reason": "Node project optional typecheck",
                        },
                    ],
                }
            },
            "sql": {"commands": {"required": [], "optional": []}, "warnings": []},
        }

    def _build_command(
        self,
        raw: dict,
        project_path: Path,
        fallback_timeout: int,
        required: bool,
    ) -> TestCommand:
        return TestCommand(
            name=raw["name"],
            command=raw["command"],
            cwd=str(project_path),
            reason=raw["reason"],
            timeout_seconds=raw.get("timeout_seconds", fallback_timeout),
            required=required,
        )

    def _should_include_command(
        self,
        project_type: ProjectType,
        command: TestCommand,
        project_path: Path,
    ) -> bool:
        if project_type.language == "python":
            if command.name == "pytest":
                return (project_path / "tests").exists() or project_type.framework == "pytest"
            if command.name == "ruff":
                return (project_path / "pyproject.toml").exists()
        if project_type.language == "dotnet" and command.name == "dotnet-test":
            return bool(
                list(project_path.rglob("*Test*.csproj"))
                or list(project_path.rglob("*Tests*.csproj"))
            )
        if project_type.language == "node":
            package_json = project_path / "package.json"
            if not package_json.exists():
                return False
            scripts = json.loads(package_json.read_text(encoding="utf-8")).get("scripts", {})
            if command.name == "npm-test":
                return "test" in scripts
            if command.name == "npm-lint":
                return "lint" in scripts
            if command.name == "npm-typecheck":
                return "typecheck" in scripts
        return True

    def _is_doc_only_change(self, changed_files: list[str]) -> bool:
        if not changed_files:
            return False
        lowered = [item.lower() for item in changed_files]
        return all(
            item.endswith(".md") or item.startswith("docs/") or item == "readme.md"
            for item in lowered
        )
