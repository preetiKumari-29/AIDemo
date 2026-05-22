"""
Application configuration using Pydantic Settings.

All settings can be overridden via environment variables or a .env file.
"""
from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables or .env file."""

    # Application
    APP_NAME: str = "Customer Details API v2"
    APP_VERSION: str = "2.0.0"
    APP_DESCRIPTION: str = (
        "A production-ready CRUD API for customer details management "
        "backed by a relational database via SQLAlchemy."
    )
    DEBUG: bool = False

    # Database
    DATABASE_URL: str = "sqlite:///./customers_v2.db"
    # For PostgreSQL:  postgresql+psycopg2://user:pass@host:5432/dbname
    # For MySQL:       mysql+pymysql://user:pass@host:3306/dbname

    # API
    API_PREFIX: str = "/api/v2"
    CORS_ORIGINS: list[str] = ["*"]

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
    )


@lru_cache
def get_settings() -> Settings:
    """Return cached settings instance (singleton)."""
    return Settings()
