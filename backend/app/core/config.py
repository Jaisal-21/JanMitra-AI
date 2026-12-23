from __future__ import annotations

import os
from functools import lru_cache
from typing import List

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    APP_NAME: str = "JanMitra AI"
    APP_ENV: str = "development"
    DEBUG: bool = True
    API_V1_PREFIX: str = "/api/v1"
    DEMO_MODE: bool = True
    FRONTEND_URL: str = "http://localhost:3000"
    ALLOWED_ORIGINS: str = "http://localhost:3000,http://127.0.0.1:3000"

    # Security
    SECRET_KEY: str = "dev-only-janmitra-secret-key-replace-in-production-32bytes"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 120
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    ALGORITHM: str = "HS256"

    # Database
    DATABASE_URL: str = "sqlite:///./janmitra.db"

    # Optional Redis
    REDIS_URL: str = ""

    # AI / LLM
    LLM_PROVIDER: str = "demo"  # demo | ollama | openai | gemini
    LLM_MODEL: str = ""
    LLM_TEMPERATURE: float = 0.1
    OLLAMA_BASE_URL: str = "http://localhost:11434"
    OLLAMA_MODEL: str = "llama3.2"
    OPENAI_API_KEY: str = ""
    OPENAI_BASE_URL: str = "https://api.openai.com/v1"
    GEMINI_API_KEY: str = ""

    # Embeddings
    EMBEDDING_PROVIDER: str = "local_tfidf"  # local_tfidf | sentence_transformers | ollama | openai
    EMBEDDING_MODEL: str = "intfloat/multilingual-e5-small"

    # Multilingual / Speech
    BHASHINI_USER_ID: str = ""
    BHASHINI_ULCA_API_KEY: str = ""
    BHASHINI_INFERENCE_KEY: str = ""
    WHISPER_MODEL: str = "base"

    # OCR / Uploads
    MAX_UPLOAD_SIZE_MB: int = 5
    ALLOWED_UPLOAD_EXTENSIONS: str = "pdf,jpg,jpeg,png"
    AUTO_DELETE_TEMP_UPLOADS: bool = True
    TEMP_UPLOAD_DIR: str = "./tmp_uploads"
    TESSERACT_CMD: str = ""

    # Privacy & Retention
    DATA_RETENTION_DAYS: int = 365
    REDACT_PII_BEFORE_EXTERNAL_LLM: bool = True

    # Rate Limiting (requests per minute per IP)
    RATE_LIMIT_PER_MINUTE: int = 120

    # Optional Email Notifications / OTP Verification (SMTP)
    SMTP_HOST: str = ""
    SMTP_PORT: int = 587
    SMTP_USER: str = ""
    SMTP_PASSWORD: str = ""
    SMTP_FROM: str = "noreply@janmitra.ai"

    @property
    def cors_origins(self) -> List[str]:
        return [o.strip() for o in self.ALLOWED_ORIGINS.split(",") if o.strip()]

    @property
    def allowed_extensions_list(self) -> List[str]:
        return [e.strip().lower().lstrip(".") for e in self.ALLOWED_UPLOAD_EXTENSIONS.split(",") if e.strip()]

    @property
    def is_sqlite(self) -> bool:
        return self.DATABASE_URL.startswith("sqlite")


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
os.makedirs(settings.TEMP_UPLOAD_DIR, exist_ok=True)
