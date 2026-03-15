from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import computed_field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "Voice1CAssistantBackend"
    app_host: str = "0.0.0.0"
    app_port: int = 8000
    debug: bool = True
    environment: str = "development"
    api_prefix: str = "/api/v1"
    cors_origins: str = "http://localhost:8001,http://127.0.0.1:8001,http://localhost:3000,http://127.0.0.1:3000"

    postgres_db: str = "voice_1c"
    postgres_user: str = "postgres"
    postgres_password: str = "postgres"
    postgres_host: str = "localhost"
    postgres_port: int = 5432
    database_url: str | None = None
    storage_provider: Literal["auto", "postgres", "memory"] = "auto"

    embedding_provider: Literal["auto", "sentence_transformers", "hash"] = "auto"
    embedding_model_name: str = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
    embedding_dimension: int = 384

    asr_provider: Literal["auto", "faster_whisper", "mock"] = "auto"
    asr_model_size: str = "tiny"
    asr_device: str = "cpu"
    asr_compute_type: str = "int8"
    asr_language: str | None = "ru"

    models_local_only: bool = False
    model_cache_dir: Path = BASE_DIR / ".cache"
    knowledge_base_dir: Path = BASE_DIR / "data" / "knowledge_base"
    upload_dir: Path = BASE_DIR / "data" / "uploads"

    chunk_size: int = 700
    chunk_overlap: int = 140
    retrieval_limit: int = 4
    answer_sentence_limit: int = 3
    auto_ingest_on_startup: bool = True

    @field_validator("debug", "models_local_only", "auto_ingest_on_startup", mode="before")
    @classmethod
    def parse_boolish(cls, value: bool | str) -> bool:
        if isinstance(value, bool):
            return value
        lowered = value.strip().lower()
        if lowered in {"1", "true", "yes", "on", "debug", "development"}:
            return True
        if lowered in {"0", "false", "no", "off", "release", "production"}:
            return False
        return bool(value)

    @computed_field(return_type=str)
    @property
    def sqlalchemy_database_uri(self) -> str:
        if self.database_url:
            return self.database_url
        return (
            f"postgresql+psycopg://{self.postgres_user}:{self.postgres_password}"
            f"@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
        )

    @property
    def cors_origins_list(self) -> list[str]:
        value = self.cors_origins
        if not value:
            return []
        if value.startswith("["):
            return json.loads(value)
        return [item.strip() for item in value.split(",") if item.strip()]

    def ensure_directories(self) -> None:
        self.model_cache_dir.mkdir(parents=True, exist_ok=True)
        self.knowledge_base_dir.mkdir(parents=True, exist_ok=True)
        self.upload_dir.mkdir(parents=True, exist_ok=True)


@lru_cache
def get_settings() -> Settings:
    return Settings()
