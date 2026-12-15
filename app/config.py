from functools import lru_cache
from typing import Annotated

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, NoDecode, SettingsConfigDict

from app.llm.client import LlmEndpoint


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    port: int = Field(default=8000, ge=1, le=65535)
    cors_origins: Annotated[list[str], NoDecode] = ["https://alkok.dobbymin.cloud"]

    # 멀티 프로바이더 LLM 설정 (OpenAI-compatible)
    llm_primary_base_url: str = ""
    llm_primary_api_key: str = ""
    llm_primary_model: str = ""
    llm_fallback_base_url: str = ""
    llm_fallback_api_key: str = ""
    llm_fallback_model: str = ""

    # 기존 NVIDIA NIM 환경변수 하위 호환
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

    @field_validator("llm_primary_base_url", "llm_fallback_base_url")
    @classmethod
    def _strip_optional_trailing_slash(cls, value: str) -> str:
        if not value:
            return ""
        if not value.startswith(("http://", "https://")):
            raise ValueError("base URL must start with http:// or https://")
        return value.rstrip("/")

    def llm_endpoints(
        self, primary_model: str | None = None, fallback_model: str | None = None
    ) -> list[LlmEndpoint]:
        p_base = self.llm_primary_base_url or self.nim_base_url
        p_key = self.llm_primary_api_key or self.nvidia_api_key
        p_model = primary_model or self.llm_primary_model or self.nim_primary_model
        p_extra = (
            {"chat_template_kwargs": {"enable_thinking": False}} if "nvidia.com" in p_base else {}
        )

        # 키 없는 별도 제공자는 401만 내므로 1순위 제공자 폴백을 유지한다.
        if self.llm_fallback_base_url and self.llm_fallback_api_key:
            fb_base = self.llm_fallback_base_url
            fb_key = self.llm_fallback_api_key
            # 스펙의 모델명은 1순위 제공자 기준이라 별도 제공자에는 넘기지 않는다.
            fb_model = self.llm_fallback_model or "gemini-2.5-flash-lite"
        else:
            fb_base = p_base
            fb_key = p_key
            fb_model = fallback_model or self.llm_fallback_model or self.nim_fallback_model
        fb_extra = (
            {"chat_template_kwargs": {"enable_thinking": False}} if "nvidia.com" in fb_base else {}
        )

        return [
            LlmEndpoint(p_base, p_key, p_model, p_extra),
            LlmEndpoint(fb_base, fb_key, fb_model, fb_extra),
        ]


@lru_cache
def get_settings() -> Settings:
    return Settings()
