from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Potato Agronomy Report Service"
    app_env: str = "development"
    database_url: str = "sqlite:///./agronomy.db"
    base_url: str = "http://127.0.0.1:8000"
    nominatim_user_agent: str = "potato-agronomy-report-service/1.0"
    http_timeout_seconds: float = 8.0

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


@lru_cache
def get_settings() -> Settings:
    return Settings()
