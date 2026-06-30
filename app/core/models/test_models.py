"""Models for automated test verification workflow."""

from pydantic import BaseModel, Field


class ProjectType(BaseModel):
    """Detected project type information."""

    __test__ = False

    language: str
    framework: str | None = None
    confidence: float
    evidence: list[str] = Field(default_factory=list)


class TestCommand(BaseModel):
    """A single safe test or validation command."""

    __test__ = False

    name: str
    command: list[str]
    cwd: str
    reason: str
    timeout_seconds: int = 120
    required: bool = True


class TestPlan(BaseModel):
    """A planned set of test commands."""

    __test__ = False

    project_types: list[ProjectType] = Field(default_factory=list)
    commands: list[TestCommand] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)
    uncertainties: list[str] = Field(default_factory=list)


class TestCommandResult(BaseModel):
    """Execution result for a test command."""

    __test__ = False

    name: str
    command: list[str]
    cwd: str
    exit_code: int
    passed: bool
    duration_seconds: float
    stdout_path: str | None = None
    stderr_path: str | None = None
    log_index_path: str | None = None
    stdout_preview: str = ""
    stderr_preview: str = ""
    timed_out: bool = False
    error_message: str | None = None
    failure_category: str | None = None
    failure_summary: str | None = None


class TestRunResult(BaseModel):
    """Aggregate result of test command execution."""

    __test__ = False

    passed: bool
    total_commands: int
    passed_commands: int
    failed_commands: int
    results: list[TestCommandResult] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)
    errors: list[str] = Field(default_factory=list)


class ProjectDetectionResult(BaseModel):
    """Output of project type detection."""

    __test__ = False

    project_types: list[ProjectType] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)
    uncertainties: list[str] = Field(default_factory=list)


class TestPipelineResult(BaseModel):
    """Top-level output of test pipeline."""

    __test__ = False

    test_plan: TestPlan
    test_run_result: TestRunResult
    report_markdown_path: str
    report_json_path: str
