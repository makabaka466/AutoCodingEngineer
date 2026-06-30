"""Application configuration."""

from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime settings for the application."""

    output_dir: Path = Path("outputs")
    top_k: int = 10
    context_lines: int = 5
    include_snippets: bool = True
    protected_rules_path: Path = Path("config/protected_rules.yaml")
    llm_enabled: bool = False
    llm_provider: str = "ollama"
    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "deepseek-r1:8b"
    llm_timeout_seconds: int = 60
    model_config = SettingsConfigDict(
        env_prefix="AUTO_TASK_AGENT_",
        env_file=".env",
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    """Return application settings."""
    return Settings()
