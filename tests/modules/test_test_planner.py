from pathlib import Path

from app.core.models.test_models import ProjectType
from app.modules.test_planner.service import TestPlannerService


def test_test_planner_generates_python_pytest_and_ruff_commands(tmp_path: Path):
    project_types = [ProjectType(language="python", framework="pytest", confidence=0.95)]
    (tmp_path / "pyproject.toml").write_text("[project]\nname='demo'\n", encoding="utf-8")

    plan = TestPlannerService().build(project_path=tmp_path, project_types=project_types)

    commands = [item.command for item in plan.commands]
    assert ["python", "-m", "pytest", "-v"] in commands
    assert ["python", "-m", "ruff", "check", "."] in commands


def test_test_planner_generates_dotnet_commands(tmp_path: Path):
    project_types = [ProjectType(language="dotnet", framework=".NET", confidence=0.9)]
    (tmp_path / "Demo.sln").write_text("solution", encoding="utf-8")
    (tmp_path / "Demo.Tests.csproj").write_text("<Project />", encoding="utf-8")

    plan = TestPlannerService().build(project_path=tmp_path, project_types=project_types)

    commands = [item.command for item in plan.commands]
    assert ["dotnet", "build"] in commands
    assert ["dotnet", "test"] in commands


def test_test_planner_reads_node_scripts(tmp_path: Path):
    project_types = [ProjectType(language="node", framework="npm-scripts", confidence=0.9)]
    (tmp_path / "package.json").write_text(
        '{"scripts":{"test":"vitest","lint":"eslint .","typecheck":"tsc --noEmit"}}',
        encoding="utf-8",
    )

    plan = TestPlannerService().build(project_path=tmp_path, project_types=project_types)

    commands = [item.command for item in plan.commands]
    assert ["npm", "test"] in commands
    assert ["npm", "run", "lint"] in commands
    assert ["npm", "run", "typecheck"] in commands


def test_test_planner_returns_sql_warning_when_runtime_execution_is_not_supported(tmp_path: Path):
    project_types = [ProjectType(language="sql", confidence=0.8)]

    plan = TestPlannerService().build(project_path=tmp_path, project_types=project_types)

    assert plan.commands == []
    assert plan.warnings


def test_test_planner_validates_manual_test_command(tmp_path: Path):
    project_types = [ProjectType(language="python", confidence=0.9)]

    plan = TestPlannerService().build(
        project_path=tmp_path,
        project_types=project_types,
        manual_commands=[["python", "-m", "pytest", "-v"]],
    )

    assert plan.commands[0].command == ["python", "-m", "pytest", "-v"]


def test_test_planner_recommends_python_checks_from_changed_files(tmp_path: Path):
    project_types = [ProjectType(language="python", framework="pytest", confidence=0.95)]
    (tmp_path / "pyproject.toml").write_text("[project]\nname='demo'\n", encoding="utf-8")

    plan = TestPlannerService().build(
        project_path=tmp_path,
        project_types=project_types,
        changed_files=["src/demo.py"],
    )

    commands = [item.command for item in plan.commands]
    assert ["python", "-m", "pytest", "-v"] in commands
    assert ["python", "-m", "ruff", "check", "."] in commands


def test_test_planner_marks_doc_only_commands_optional(tmp_path: Path):
    project_types = [ProjectType(language="python", framework="pytest", confidence=0.95)]
    (tmp_path / "pyproject.toml").write_text("[project]\nname='demo'\n", encoding="utf-8")

    plan = TestPlannerService().build(
        project_path=tmp_path,
        project_types=project_types,
        changed_files=["README.md", "docs/guide.md"],
    )

    assert plan.commands
    assert all(command.required is False for command in plan.commands)
