import os
from contextlib import aclosing

import httpx

from app.config import Settings
from app.guardrail.note_judge import is_note_relevant
from app.guardrail.prefix_filter import PrefixGuardrail, Verdict
from app.nim.client import NimClient, UpstreamUnavailableError
from app.specs.loader import SkillSpec, SpecRegistry

# NIM 무료 한도(약 40 RPM)보다 낮게 유지: 35 RPM ≈ 1.72초 간격
DEFAULT_INTERVAL_SECONDS = 1.8


def load_settings() -> Settings:
    # 스크립트는 IP 해싱을 쓰지 않으므로 필수 설정인 salt 는 자리 채움 값으로 충족한다.
    return Settings(ip_hash_salt=os.environ.get("IP_HASH_SALT", "script-unused-salt"))


def load_specs() -> SpecRegistry:
    return SpecRegistry.load()


def models_for(spec: SkillSpec, settings: Settings) -> list[str]:
    return [
        spec.model.primary or settings.nim_primary_model,
        spec.model.fallback or settings.nim_fallback_model,
    ]


def make_client(settings: Settings) -> tuple[httpx.AsyncClient, NimClient]:
    http = httpx.AsyncClient(timeout=httpx.Timeout(60.0, connect=5.0))
    return http, NimClient(http, settings.nim_base_url, settings.nvidia_api_key)


async def generate(
    nim: NimClient, spec: SkillSpec, models: list[str], normalized: dict[str, str]
) -> tuple[str, str, str]:
    """(status, text, model) 반환. status: ok | truncated | rejected | empty | unavailable."""
    guard = PrefixGuardrail()
    parts: list[str] = []
    used = models[0]
    finish_reasons: list[str] = []
    try:
        if "note" in normalized and not await is_note_relevant(
            nim, spec, models, normalized["note"]
        ):
            return "rejected", "", used
        stream = nim.stream_with_fallback(
            models,
            spec.build_messages(normalized),
            spec.model.temperature,
            spec.model.max_tokens,
            finish_reasons,
        )
        async with aclosing(stream):
            async for used, delta in stream:
                verdict, release = guard.feed(delta)
                if verdict is Verdict.REJECTED:
                    return "rejected", "", used
                if verdict is Verdict.PASSED:
                    parts.append(release)
    except UpstreamUnavailableError:
        return "unavailable", "", used
    if not parts and guard.finish() is Verdict.REJECTED:
        return "rejected", "", used
    text = "".join(parts).strip()
    if "length" in finish_reasons:
        return "truncated", text, used
    return ("ok" if text else "empty"), text, used
