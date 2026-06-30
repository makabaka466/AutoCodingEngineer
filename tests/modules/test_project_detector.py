from pathlib import Path

from app.modules.project_detector.service import ProjectDetectorService


def test_project_detector_identifies_python_pytest_project(tmp_path: Path):
    (tmp_path / "pyproject.toml").write_text(
        "[project]\nname = 'demo'\n[project.optional-dependencies]\ndev=['pytest']\n",
        encoding="utf-8",
    )
    (tmp_path / "tests").mkdir()
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "demo.py").write_text("def demo():\n    return 1\n", encoding="utf-8")

    result = ProjectDetectorService().detect(tmp_path)

    assert any(item.language == "python" for item in result.project_types)
    assert any(item.framework == "pytest" for item in result.project_types)
    assert not result.uncertainties


def test_project_detector_identifies_dotnet_project(tmp_path: Path):
    (tmp_path / "Demo.sln").write_text(
        "Microsoft Visual Studio Solution File",
        encoding="utf-8",
    )
    (tmp_path / "Demo.csproj").write_text(
        "<Project Sdk=\"Microsoft.NET.Sdk\" />",
        encoding="utf-8",
    )
    (tmp_path / "Program.cs").write_text(
        "var builder = WebApplication.CreateBuilder(args);",
        encoding="utf-8",
    )
    (tmp_path / "Tests").mkdir()

    result = ProjectDetectorService().detect(tmp_path)

    assert any(item.language == "dotnet" for item in result.project_types)


def test_project_detector_identifies_node_project(tmp_path: Path):
    (tmp_path / "package.json").write_text(
        '{"name":"demo","scripts":{"test":"vitest","lint":"eslint .","typecheck":"tsc --noEmit"}}',
        encoding="utf-8",
    )
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "index.ts").write_text("export const demo = 1;", encoding="utf-8")

    result = ProjectDetectorService().detect(tmp_path)

    assert any(item.language == "node" for item in result.project_types)


def test_project_detector_identifies_sql_project(tmp_path: Path):
    (tmp_path / "migrations").mkdir()
    (tmp_path / "migrations" / "001_init.sql").write_text(
        "CREATE TABLE demo(id INT);",
        encoding="utf-8",
    )

    result = ProjectDetectorService().detect(tmp_path)

    assert any(item.language == "sql" for item in result.project_types)


def test_project_detector_reports_uncertainty_for_unknown_project(tmp_path: Path):
    (tmp_path / "notes.txt").write_text("plain text only", encoding="utf-8")

    result = ProjectDetectorService().detect(tmp_path)

    assert result.project_types == []
    assert result.uncertainties
