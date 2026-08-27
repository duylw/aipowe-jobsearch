import os
from typing import List, Optional
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # Application Environment
    APP_ENV: str = "development"
    APP_NAME: str = "AI-Powered Job Aggregator"
    API_V1_STR: str = "/api/v1"
    API_PORT: int = 8000
    SECRET_KEY: str = "supersecretkeyforjobaggregator2026_change_in_production"
    DEBUG: bool = True

    # PostgreSQL Configuration
    POSTGRES_DB: str = "job_aggregator"
    POSTGRES_USER: str = "postgres"
    POSTGRES_PASSWORD: str = "postgres"
    POSTGRES_HOST: str = "127.0.0.1"
    POSTGRES_PORT: int = 5433
    DATABASE_URL: Optional[str] = None

    @property
    def sync_database_url(self) -> str:
        if self.DATABASE_URL:
            return self.DATABASE_URL
        return f"postgresql://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}@{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"

    # Apache Solr Configuration
    SOLR_HOST: str = "127.0.0.1"
    SOLR_PORT: int = 8983
    SOLR_CORE: str = "job_listings"
    SOLR_URL: Optional[str] = None

    @property
    def sync_solr_url(self) -> str:
        if self.SOLR_URL:
            return self.SOLR_URL
        return f"http://{self.SOLR_HOST}:{self.SOLR_PORT}/solr/{self.SOLR_CORE}"

    # MongoDB Configuration
    MONGO_HOST: str = "127.0.0.1"
    MONGO_PORT: int = 27017
    MONGO_DB: str = "job_raw_db"
    MONGO_URI: Optional[str] = None

    @property
    def sync_mongo_uri(self) -> str:
        if self.MONGO_URI:
            return self.MONGO_URI
        return f"mongodb://{self.MONGO_HOST}:{self.MONGO_PORT}/{self.MONGO_DB}"

    # Redis Configuration
    REDIS_HOST: str = "127.0.0.1"
    REDIS_PORT: int = 6379
    REDIS_DB: int = 0
    REDIS_URL: Optional[str] = None
    REDIS_CACHE_TTL: int = 300  # 5 minutes

    @property
    def sync_redis_url(self) -> str:
        if self.REDIS_URL:
            return self.REDIS_URL
        return f"redis://{self.REDIS_HOST}:{self.REDIS_PORT}/{self.REDIS_DB}"

    # AI / LLM Configuration
    GEMINI_API_KEY: Optional[str] = None
    ANTHROPIC_API_KEY: Optional[str] = None

    # CORS
    BACKEND_CORS_ORIGINS: List[str] = ["*"]

    model_config = SettingsConfigDict(
        env_file=[
            os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), ".env"),
            ".env"
        ],
        env_file_encoding="utf-8",
        extra="ignore"
    )


settings = Settings()
