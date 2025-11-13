"""Configuration settings for the AI Gateway Router."""
from typing import Optional
from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # API Keys
    openai_api_key: str = Field(..., env="OPENAI_API_KEY")
    anthropic_api_key: str = Field(..., env="ANTHROPIC_API_KEY")

    # Database
    database_url: str = Field(
        default="sqlite+aiosqlite:///./ai_gateway.db",
        env="DATABASE_URL"
    )

    # Redis
    redis_url: Optional[str] = Field(default=None, env="REDIS_URL")

    # Application
    app_env: str = Field(default="development", env="APP_ENV")
    debug: bool = Field(default=True, env="DEBUG")
    log_level: str = Field(default="INFO", env="LOG_LEVEL")
    api_host: str = Field(default="0.0.0.0", env="API_HOST")
    api_port: int = Field(default=8000, env="API_PORT")

    # Model Configuration
    default_model: str = Field(default="claude-haiku", env="DEFAULT_MODEL")
    enable_caching: bool = Field(default=True, env="ENABLE_CACHING")
    cache_ttl: int = Field(default=3600, env="CACHE_TTL")

    # Cost per 1K tokens (in USD)
    cost_gpt4_input: float = Field(default=0.03, env="COST_GPT4_INPUT")
    cost_gpt4_output: float = Field(default=0.06, env="COST_GPT4_OUTPUT")
    cost_sonnet_input: float = Field(default=0.003, env="COST_SONNET_INPUT")
    cost_sonnet_output: float = Field(default=0.015, env="COST_SONNET_OUTPUT")
    cost_haiku_input: float = Field(default=0.00025, env="COST_HAIKU_INPUT")
    cost_haiku_output: float = Field(default=0.00125, env="COST_HAIKU_OUTPUT")

    # Routing Thresholds
    complexity_threshold_high: float = Field(default=0.7, env="COMPLEXITY_THRESHOLD_HIGH")
    complexity_threshold_medium: float = Field(default=0.4, env="COMPLEXITY_THRESHOLD_MEDIUM")
    token_threshold_high: int = Field(default=2000, env="TOKEN_THRESHOLD_HIGH")
    token_threshold_medium: int = Field(default=500, env="TOKEN_THRESHOLD_MEDIUM")

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False


# Global settings instance
settings = Settings()
