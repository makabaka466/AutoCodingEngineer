from pathlib import Path

from app.core.models.test_models import ProjectType
from app.modules.test_planner.service import TestPlannerService


def test_test_planner_uses_default_profile_when_yaml_missing(tmp_path: Path):
    project_types = [ProjectType(language="python", framework="pytest", confidence=0.95)]
    (tmp_path / "pyproject.toml").write_text("[project]\nname='demo'\n", encoding="utf-8")

    plan = TestPlannerService().build(project_path=tmp_path, project_types=project_types)

    commands = [item.command for item in plan.commands]
    assert ["python", "-m", "pytest", "-v"] in commands


def test_test_planner_uses_yaml_profile_when_present(tmp_path: Path):
    project_types = [ProjectType(language="python", framework="pytest", confidence=0.95)]
    (tmp_path / "pyproject.toml").write_text("[project]\nname='demo'\n", encoding="utf-8")
    profile_path = tmp_path / "test_profiles.yaml"
    profile_path.write_text(
        "test_profiles:\n"
        "  python:\n"
        "    commands:\n"
        "      required:\n"
        "        - name: pytest-fast\n"
        "          command: ['python', '-m', 'pytest', '-q']\n"
        "          timeout_seconds: 60\n"
        "          reason: custom profile\n"
        "      optional: []\n",
        encoding="utf-8",
    )

    plan = TestPlannerService(profile_path=profile_path).build(
        project_path=tmp_path,
        project_types=project_types,
    )

    assert ["python", "-m", "pytest", "-q"] in [item.command for item in plan.commands]
