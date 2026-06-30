"""Models for optional LLM-assisted analysis."""

from pydantic import BaseModel, Field


class LLMAnalysisResult(BaseModel):
    """Structured result from an optional LLM analysis pass."""

    enabled: bool
    provider: str = "ollama"
    model: str = "deepseek-r1:8b"
    success: bool
    summary: str | None = None
    task_type: str | None = None
    task_type_reason: str | None = None
    possible_root_causes: list[str] = Field(default_factory=list)
    suggested_solution_plan: list[str] = Field(default_factory=list)
    affected_modules: list[str] = Field(default_factory=list)
    required_resources: list[str] = Field(default_factory=list)
    risks: list[str] = Field(default_factory=list)
    uncertainties: list[str] = Field(default_factory=list)
    need_human_confirmation: bool = True
    raw_output_preview: str | None = None
    error_message: str | None = None
