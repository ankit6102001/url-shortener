from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    mongodb_url: str = "mongodb://localhost:27017/urlshortener"
    redis_url: str = "redis://localhost:6379/0"
    base_url: str = "http://localhost:8000"
    secret_key: str = "change-me-in-production"
    log_level: str = "INFO"
    rate_limit_requests: int = 100
    rate_limit_period: int = 60
    default_expiry_days: int = 365
    min_short_code_length: int = 4
    max_short_code_length: int = 16
    
    class Config:
        env_file = ".env"


@lru_cache()
def get_settings() -> Settings:
    return Settings()
