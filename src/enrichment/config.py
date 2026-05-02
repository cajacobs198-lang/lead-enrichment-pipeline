from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    enrichment_mode: str = "mock"  # 'mock' | 'live'
    database_url: str = "sqlite:///./enrich.db"
    redis_url: str = "redis://localhost:6379/0"

    clearbit_api_key: str = ""
    apollo_api_key: str = ""
    pdl_api_key: str = ""

    cache_ttl_hours: int = 168
    log_level: str = "INFO"

    # When two providers disagree on a field, higher trust wins.
    # Tweak per your real-world experience with each vendor.
    provider_trust: dict[str, int] = {
        "clearbit": 3,
        "pdl": 2,
        "apollo": 1,
        "mock": 0,
    }


@lru_cache
def settings() -> Settings:
    return Settings()
