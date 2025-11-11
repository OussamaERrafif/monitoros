"""Application settings and configuration management."""

from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field
from typing import Literal


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False
    )
    
    # AI Configuration
    ai_backend: Literal["ollama", "openai", "pattern"] = Field(
        default="pattern",
        description="AI backend to use for command parsing"
    )
    openai_api_key: str = Field(
        default="",
        description="OpenAI API key"
    )
    ollama_host: str = Field(
        default="http://localhost:11434",
        description="Ollama server host"
    )
    ollama_model: str = Field(
        default="llama2",
        description="Ollama model to use"
    )
    
    # Dashboard Settings
    refresh_rate: float = Field(
        default=1.0,
        description="Dashboard refresh rate in seconds"
    )
    default_theme: str = Field(
        default="dark",
        description="Default color theme"
    )
    
    # System Settings
    max_processes_display: int = Field(
        default=20,
        description="Maximum number of processes to display"
    )
    history_length: int = Field(
        default=60,
        description="Number of data points to keep for graphs"
    )


# Global settings instance
settings = Settings()
