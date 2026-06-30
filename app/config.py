"""Application configuration."""

from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime settings for the application."""

    output_dir: Path = Path("outputs")
    model_config = SettingsConfigDict(
        env_prefix="AUTO_TASK_AGENT_",
        env_file=".env",
        extra="ignore",
    )


def get_settings() -> Settings:
    """Return application settings."""
    return Settings()
