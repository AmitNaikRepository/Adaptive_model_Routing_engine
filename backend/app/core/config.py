"""Configuration settings for the AI Gateway Router."""
from typing import Optional
from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # API Keys
    groq_api_key: str = Field(..., env="GROQ_API_KEY")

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
    default_model: str = Field(default="llama-3.1-8b-instant", env="DEFAULT_MODEL")
    enable_caching: bool = Field(default=True, env="ENABLE_CACHING")
    cache_ttl: int = Field(default=3600, env="CACHE_TTL")

    # Cost per 1K tokens (in USD)
    # Groq Llama 3.1 8B Instant
    cost_llama_8b_input: float = Field(default=0.00005, env="COST_LLAMA_8B_INPUT")
    cost_llama_8b_output: float = Field(default=0.00008, env="COST_LLAMA_8B_OUTPUT")

    # Groq Llama 3.1 70B Versatile
    cost_llama_70b_input: float = Field(default=0.00059, env="COST_LLAMA_70B_INPUT")
    cost_llama_70b_output: float = Field(default=0.00079, env="COST_LLAMA_70B_OUTPUT")

    # Groq Mixtral 8x7B
    cost_mixtral_input: float = Field(default=0.00024, env="COST_MIXTRAL_INPUT")
    cost_mixtral_output: float = Field(default=0.00024, env="COST_MIXTRAL_OUTPUT")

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
