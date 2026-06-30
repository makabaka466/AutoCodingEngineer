"""Detect project types from repository structure."""

import json
from pathlib import Path

from app.core.models.test_models import ProjectDetectionResult, ProjectType


class ProjectDetectorService:
    """Detect likely project types using file-system evidence."""

    def detect(self, project_path: Path) -> ProjectDetectionResult:
        root = project_path.resolve()
        project_types: list[ProjectType] = []

        python_type = self._detect_python(root)
        if python_type is not None:
            project_types.append(python_type)

        dotnet_type = self._detect_dotnet(root)
        if dotnet_type is not None:
            project_types.append(dotnet_type)

        node_type = self._detect_node(root)
        if node_type is not None:
            project_types.append(node_type)

        sql_type = self._detect_sql(root)
        if sql_type is not None:
            project_types.append(sql_type)

        uncertainties: list[str] = []
        if not project_types:
            uncertainties.append(
                "Unable to detect a supported project type from repository evidence."
            )

        return ProjectDetectionResult(project_types=project_types, uncertainties=uncertainties)

    def _detect_python(self, root: Path) -> ProjectType | None:
        evidence: list[str] = []
        if (root / "pyproject.toml").exists():
            evidence.append("Detected pyproject.toml")
        if (root / "requirements.txt").exists():
            evidence.append("Detected requirements.txt")
        if (root / "setup.py").exists():
            evidence.append("Detected setup.py")
        if (root / "tests").exists():
            evidence.append("Detected tests directory")
        if list(root.rglob("*.py")):
            evidence.append("Detected Python source files")

        if not evidence:
            return None

        framework = None
        if (root / "pytest.ini").exists():
            framework = "pytest"
            evidence.append("Detected pytest.ini")
        elif (root / "pyproject.toml").exists():
            content = (root / "pyproject.toml").read_text(encoding="utf-8")
            if "pytest" in content:
                framework = "pytest"
                evidence.append("Detected pytest configuration or dependency")

        return ProjectType(
            language="python",
            framework=framework,
            confidence=0.95 if framework else 0.85,
            evidence=evidence,
        )

    def _detect_dotnet(self, root: Path) -> ProjectType | None:
        evidence: list[str] = []
        if list(root.glob("*.sln")):
            evidence.append("Detected solution file")
        if list(root.rglob("*.csproj")):
            evidence.append("Detected C# project file")
        if (root / "Program.cs").exists():
            evidence.append("Detected Program.cs")
        if (root / "appsettings.json").exists():
            evidence.append("Detected appsettings.json")

        if not evidence:
            return None

        return ProjectType(
            language="dotnet",
            framework=".NET",
            confidence=0.9,
            evidence=evidence,
        )

    def _detect_node(self, root: Path) -> ProjectType | None:
        evidence: list[str] = []
        package_json = root / "package.json"
        if package_json.exists():
            evidence.append("Detected package.json")
        if (root / "package-lock.json").exists():
            evidence.append("Detected package-lock.json")
        if (root / "pnpm-lock.yaml").exists():
            evidence.append("Detected pnpm-lock.yaml")
        if (root / "yarn.lock").exists():
            evidence.append("Detected yarn.lock")
        if list(root.rglob("*.ts")) or list(root.rglob("*.js")):
            evidence.append("Detected JavaScript or TypeScript sources")

        if not evidence:
            return None

        framework = None
        if package_json.exists():
            package_data = json.loads(package_json.read_text(encoding="utf-8"))
            if package_data.get("scripts", {}).get("test"):
                framework = "npm-scripts"
                evidence.append("Detected test script")

        return ProjectType(
            language="node",
            framework=framework,
            confidence=0.9 if framework else 0.8,
            evidence=evidence,
        )

    def _detect_sql(self, root: Path) -> ProjectType | None:
        evidence: list[str] = []
        if list(root.rglob("*.sql")):
            evidence.append("Detected SQL files")
        if (root / "sql").exists():
            evidence.append("Detected sql directory")
        if (root / "migrations").exists():
            evidence.append("Detected migrations directory")

        if not evidence:
            return None

        return ProjectType(
            language="sql",
            framework=None,
            confidence=0.8,
            evidence=evidence,
        )
