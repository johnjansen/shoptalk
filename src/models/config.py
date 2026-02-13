"""Configuration model for shoptalk settings."""
from pydantic import BaseModel, Field


class Config(BaseModel):
    """User configuration settings that persist across sessions.

    Settings are stored in ~/.shoptalk/config.toml and loaded on startup.
    Command-line arguments override config file values.
    """

    model: str = "kimi-k2.5:cloud"
    temperature: float = Field(default=0.7, ge=0.0, le=2.0)
    max_tokens: int = Field(default=1000, gt=0)
    save_directory: str = ".conversations"
