"""Build safe test plans from detected project types."""

import json
from pathlib import Path

from app.core.models.test_models import ProjectType, TestCommand, TestPlan
from app.tools.command_guard import CommandGuard


class TestPlannerService:
    """Create test plans from project detection results."""

    __test__ = False

    def build(
        self,
        project_path: Path,
        project_types: list[ProjectType],
        manual_commands: list[list[str]] | None = None,
        timeout_seconds: int = 120,
    ) -> TestPlan:
        guard = CommandGuard(project_path)
        commands: list[TestCommand] = []
        warnings: list[str] = []
        uncertainties: list[str] = []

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

        for project_type in project_types:
            if project_type.language == "python":
                commands.append(
                    TestCommand(
                        name="pytest",
                        command=["python", "-m", "pytest", "-v"],
                        cwd=str(project_path),
                        reason="Detected Python project with test support",
                        timeout_seconds=timeout_seconds,
                    )
                )
                if (project_path / "pyproject.toml").exists():
                    commands.append(
                        TestCommand(
                            name="ruff",
                            command=["python", "-m", "ruff", "check", "."],
                            cwd=str(project_path),
                            reason="Detected Python project root configuration",
                            timeout_seconds=timeout_seconds,
                            required=False,
                        )
                    )
            elif project_type.language == "dotnet":
                commands.append(
                    TestCommand(
                        name="dotnet-build",
                        command=["dotnet", "build"],
                        cwd=str(project_path),
                        reason="Detected .NET solution or project",
                        timeout_seconds=timeout_seconds,
                    )
                )
                if (
                    list(project_path.rglob("*Test*.csproj"))
                    or list(project_path.rglob("*Tests*.csproj"))
                ):
                    commands.append(
                        TestCommand(
                            name="dotnet-test",
                            command=["dotnet", "test"],
                            cwd=str(project_path),
                            reason="Detected .NET test project",
                            timeout_seconds=timeout_seconds,
                        )
                    )
            elif project_type.language == "node":
                package_json = project_path / "package.json"
                if package_json.exists():
                    scripts = json.loads(
                        package_json.read_text(encoding="utf-8")
                    ).get("scripts", {})
                    if "test" in scripts:
                        commands.append(
                            TestCommand(
                                name="npm-test",
                                command=["npm", "test"],
                                cwd=str(project_path),
                                reason="Detected npm test script",
                                timeout_seconds=timeout_seconds,
                            )
                        )
                    if "lint" in scripts:
                        commands.append(
                            TestCommand(
                                name="npm-lint",
                                command=["npm", "run", "lint"],
                                cwd=str(project_path),
                                reason="Detected npm lint script",
                                timeout_seconds=timeout_seconds,
                                required=False,
                            )
                        )
                    if "typecheck" in scripts:
                        commands.append(
                            TestCommand(
                                name="npm-typecheck",
                                command=["npm", "run", "typecheck"],
                                cwd=str(project_path),
                                reason="Detected npm typecheck script",
                                timeout_seconds=timeout_seconds,
                                required=False,
                            )
                        )
            elif project_type.language == "sql":
                warnings.append(
                    "SQL projects are limited to static review in this MVP and will not "
                    "run DB commands."
                )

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
