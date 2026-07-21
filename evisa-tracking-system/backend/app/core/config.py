"""
Application settings loaded from environment variables and .env file.

Example .env:
    DATABASE_URL=postgresql://postgres:postgres@localhost:5432/evisa_db
"""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """All configurable values for the backend."""

    # App info
    APP_NAME: str = "EES-Inspired Digital Visa Tracking System"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True

    # PostgreSQL connection string
    # Format: postgresql://USERNAME:PASSWORD@HOST:PORT/DATABASE_NAME
    DATABASE_URL: str = "postgresql://postgres:postgres@localhost:5432/evisa_db"

    # JWT settings (used in Phase 4+)
    SECRET_KEY: str = "change-this-secret-key-in-production-use-a-long-random-string"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60

    # Local file upload folder (Phase 7+)
    UPLOAD_DIR: str = "uploads"
    MAX_UPLOAD_SIZE_MB: int = 5

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
    )


@lru_cache
def get_settings() -> Settings:
    """
    Return cached settings instance.

    @lru_cache means we read .env only once (better performance).
    """
    return Settings()
