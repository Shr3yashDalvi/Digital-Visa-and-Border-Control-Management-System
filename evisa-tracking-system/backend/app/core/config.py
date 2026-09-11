"""
Application settings loaded from environment variables and .env file.

Local example (.env):
    DATABASE_URL=postgresql://postgres:postgres@localhost:5432/evisa_db
    SECRET_KEY=change_this_secret_key
    ALGORITHM=HS256
    ACCESS_TOKEN_EXPIRE_MINUTES=60
    BACKEND_CORS_ORIGINS=http://localhost:5173,http://127.0.0.1:5173
"""

from functools import lru_cache

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


# Always keep local Vite origins so local frontend keeps working.
_DEFAULT_LOCAL_ORIGINS = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
]


class Settings(BaseSettings):
    """All configurable values for the backend."""

    # App info
    APP_NAME: str = "EES-Inspired Digital Visa Tracking System"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True

    # PostgreSQL connection string
    # Format: postgresql://USERNAME:PASSWORD@HOST:PORT/DATABASE_NAME
    # Render may provide postgres:// — we normalize that below.
    DATABASE_URL: str = "postgresql://postgres:postgres@localhost:5432/evisa_db"

    # JWT settings
    SECRET_KEY: str = "change-this-secret-key-in-production-use-a-long-random-string"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60

    # Comma-separated list of allowed frontend origins (CORS)
    # Example (production):
    # BACKEND_CORS_ORIGINS=https://your-app.vercel.app,http://localhost:5173,http://127.0.0.1:5173
    BACKEND_CORS_ORIGINS: str = (
        "http://localhost:5173,http://127.0.0.1:5173"
    )

    # Local file upload folder
    UPLOAD_DIR: str = "uploads"
    MAX_UPLOAD_SIZE_MB: int = 5

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )

    @field_validator("DATABASE_URL", mode="before")
    @classmethod
    def normalize_database_url(cls, value: str) -> str:
        """
        Render sometimes gives postgres://...
        SQLAlchemy expects postgresql://...
        """
        if isinstance(value, str) and value.startswith("postgres://"):
            return value.replace("postgres://", "postgresql://", 1)
        return value

    @property
    def cors_origins_list(self) -> list[str]:
        """
        Parse BACKEND_CORS_ORIGINS into a clean list.

        Local Vite origins are always included so local development
        does not break when you only set a Vercel URL on Render.
        """
        origins: list[str] = []
        for part in self.BACKEND_CORS_ORIGINS.split(","):
            origin = part.strip().rstrip("/")
            if origin and origin not in origins:
                origins.append(origin)

        for local_origin in _DEFAULT_LOCAL_ORIGINS:
            if local_origin not in origins:
                origins.append(local_origin)

        return origins


@lru_cache
def get_settings() -> Settings:
    """
    Return cached settings instance.

    @lru_cache means we read .env / env vars only once (better performance).
    """
    return Settings()
