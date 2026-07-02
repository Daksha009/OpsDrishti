"""
Application configuration using Pydantic Settings.
Reads from environment variables and .env file.
"""

from pydantic_settings import BaseSettings
from typing import List
from functools import lru_cache


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # App
    APP_NAME: str = "OpsDrishti"
    APP_VERSION: str = "1.0.0"
    APP_ENV: str = "development"
    DEBUG: bool = True
    DEMO_MODE: bool = True  # Use demo data when Jenkins is not available

    # Google Gemini
    GOOGLE_API_KEY: str = ""
    MODEL_NAME: str = "gemini-2.5-flash"

    # Jenkins
    JENKINS_URL: str = "http://jenkins:8080"
    JENKINS_USER: str = "admin"
    JENKINS_TOKEN: str = ""

    # Database
    DATABASE_URL: str = "sqlite+aiosqlite:///./opsdrishti.db"

    # CORS
    CORS_ORIGINS: str = "http://localhost:5173,http://localhost:3000"

    @property
    def cors_origins_list(self) -> List[str]:
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",")]

    model_config = {
        "env_file": ".env",
        "env_file_encoding": "utf-8",
        "case_sensitive": True,
    }


@lru_cache()
def get_settings() -> Settings:
    """Cached settings instance -- reads .env once."""
    return Settings()
