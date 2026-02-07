"""설정 관리 - pydantic-settings 기반"""

from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class ApiKeySettings(BaseSettings):
    """API 키 설정"""

    model_config = SettingsConfigDict(env_prefix="")

    data_go_kr_api_key: str = Field(default="", alias="DATA_GO_KR_API_KEY")
    career_api_key: str = Field(default="", alias="CAREER_API_KEY")


class DatabaseSettings(BaseSettings):
    """DB 설정"""

    model_config = SettingsConfigDict(env_prefix="DB_")

    path: Path = Field(default=Path("data/ipsi_info.db"))
    supabase_url: str | None = None
    supabase_key: str | None = None


class CollectorSettings(BaseSettings):
    """수집기 설정"""

    model_config = SettingsConfigDict(env_prefix="COLLECTOR_")

    request_delay: float = 1.0
    max_retries: int = 3
    timeout: float = 30.0


class Settings(BaseSettings):
    """통합 설정"""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    api_keys: ApiKeySettings = Field(default_factory=ApiKeySettings)
    database: DatabaseSettings = Field(default_factory=DatabaseSettings)
    collector: CollectorSettings = Field(default_factory=CollectorSettings)

    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = "INFO"
    admission_year: int = 2027

    @property
    def db_path(self) -> Path:
        self.database.path.parent.mkdir(parents=True, exist_ok=True)
        return self.database.path


@lru_cache
def get_settings() -> Settings:
    """설정 싱글톤 (캐시됨)"""
    return Settings()
