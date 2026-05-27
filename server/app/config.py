from __future__ import annotations

import os
from functools import lru_cache
from typing import List

from dotenv import load_dotenv

load_dotenv()


def _normalize_db_url(url: str) -> str:
    if not url:
        return url
    u = url.replace("postgres://", "postgresql://", 1)
    if "://" not in u:
        return u
    scheme, rest = u.split("://", 1)
    if scheme == "postgresql" and "+" not in scheme:
        return f"postgresql+psycopg://{rest}"
    return u


class Settings:
    database_url: str = _normalize_db_url(
        os.getenv(
            "DATABASE_URL",
            "postgresql+psycopg://postgres:postgres@localhost:5432/exam_tests",
        )
    )
    secret_key: str = os.getenv("SECRET_KEY", "dev-secret-key")
    app_host: str = os.getenv("APP_HOST", "127.0.0.1")
    app_port: int = int(os.getenv("APP_PORT", "8000"))
    frontend_origin: str = os.getenv(
        "FRONTEND_ORIGIN",
        "http://localhost:5173,http://127.0.0.1:5173",
    )

    @property
    def cors_origins(self) -> List[str]:
        return [origin.strip() for origin in self.frontend_origin.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
