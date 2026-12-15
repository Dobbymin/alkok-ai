import os
from contextlib import aclosing

import httpx

from app.config import Settings
from app.guardrail.note_judge import is_note_relevant
from app.guardrail.prefix_filter import PrefixGuardrail, Verdict
from app.llm.client import LlmClient, LlmEndpoint, UpstreamUnavailableError
from app.specs.loader import SkillSpec, SpecRegistry

# NIM 무료 한도(약 40 RPM)보다 낮게 유지: 35 RPM ≈ 1.72초 간격
DEFAULT_INTERVAL_SECONDS = 1.8


def load_settings() -> Settings:
    # 스크립트는 IP 해싱을 쓰지 않으므로 필수 설정인 salt 는 자리 채움 값으로 충족한다.
    return Settings(ip_hash_salt=os.environ.get("IP_HASH_SALT", "script-unused-salt"))


def load_specs() -> SpecRegistry:
    return SpecRegistry.load()


def endpoints_for(spec: SkillSpec, settings: Settings) -> list[LlmEndpoint]:
    return settings.llm_endpoints(spec.model.primary, spec.model.fallback)


def make_client(settings: Settings) -> tuple[httpx.AsyncClient, LlmClient]:
    http = httpx.AsyncClient(timeout=httpx.Timeout(60.0, connect=5.0))
    return http, LlmClient(http)


async def generate(
    llm: LlmClient, spec: SkillSpec, endpoints: list[LlmEndpoint], normalized: dict[str, str]
) -> tuple[str, str, str]:
    """(status, text, model) 반환. status: ok | truncated | rejected | empty | unavailable."""
    guard = PrefixGuardrail()
    parts: list[str] = []
    used = endpoints[0].model
    finish_reasons: list[str] = []
    try:
        if "note" in normalized and not await is_note_relevant(
            llm, spec, endpoints, normalized["note"]
        ):
            return "rejected", "", used
        stream = llm.stream_with_fallback(
            endpoints,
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
