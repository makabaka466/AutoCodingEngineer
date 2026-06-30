"""Analysis output models."""

from pydantic import BaseModel, Field

from app.core.models.llm_models import LLMAnalysisResult
from app.core.models.ranked_file import RankedFile


class AnalysisResult(BaseModel):
    """Task analysis summary."""

    task_type: str
    task_type_reason: str = ""
    task_summary: str
    related_files: list[RankedFile] = Field(default_factory=list)
    possible_root_causes: list[str] = Field(default_factory=list)
    solution_plan: list[str] = Field(default_factory=list)
    required_resources: list[str] = Field(default_factory=list)
    risk_level: str
    risk_reasons: list[str] = Field(default_factory=list)
    uncertainties: list[str] = Field(default_factory=list)
    llm_analysis: LLMAnalysisResult | None = None


class ScopeControl(BaseModel):
    """Allowed and forbidden change boundaries."""

    affected_scope: list[str] = Field(default_factory=list)
    allowed_changes: list[str] = Field(default_factory=list)
    forbidden_changes: list[str] = Field(default_factory=list)
    protected_logic: list[str] = Field(default_factory=list)
    compatibility_requirements: list[str] = Field(default_factory=list)
    test_suggestions: list[str] = Field(default_factory=list)
    regression_test_suggestions: list[str] = Field(default_factory=list)
