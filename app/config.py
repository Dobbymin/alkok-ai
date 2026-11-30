from functools import lru_cache
from typing import Annotated

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, NoDecode, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    port: int = Field(default=8000, ge=1, le=65535)
    cors_origins: Annotated[list[str], NoDecode] = ["https://alkok.dobbymin.cloud"]

    nvidia_api_key: str = ""
    nim_base_url: str = "https://integrate.api.nvidia.com/v1"
    nim_primary_model: str = "nvidia/nemotron-3.5-lightning-30b-a3b"
    nim_fallback_model: str = "minimaxai/minimax-m3.1-flash"

    sqlite_db_path: str = "./data/alkok_ai.db"
    ip_hash_salt: str = Field(min_length=8)
    cache_purge_interval_seconds: float = Field(default=3600.0, gt=0)

    alkok_be_base_url: str = "https://alkok.dobbymin.cloud/api/v1"
    auto_spec_ttl_seconds: float = Field(default=600.0, gt=0)

    @field_validator("cors_origins", mode="before")
    @classmethod
    def _split_origins(cls, value: object) -> object:
        if isinstance(value, str):
            return [origin.strip() for origin in value.split(",") if origin.strip()]
        return value

    @field_validator("nim_base_url", "alkok_be_base_url")
    @classmethod
    def _strip_trailing_slash(cls, value: str) -> str:
        if not value.startswith(("http://", "https://")):
            raise ValueError("base URL must start with http:// or https://")
        return value.rstrip("/")


@lru_cache
def get_settings() -> Settings:
    return Settings()
