import asyncio
import json
import logging
import sqlite3
import time
from collections.abc import AsyncIterator
from contextlib import aclosing
from typing import Any

from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse, StreamingResponse
from pydantic import BaseModel

from app.cache.sqlite_store import CACHE_TTL_SECONDS, SqliteStore
from app.guardrail.note_judge import is_note_relevant
from app.guardrail.output_tail import trim_output
from app.guardrail.prefix_filter import PrefixGuardrail, Verdict
from app.nim.client import NimClient, UpstreamUnavailableError
from app.rate_limit.limiter import RateLimitedError, RateLimiter, extract_client_ip, hash_ip
from app.specs.auto import SkillMetaUnavailableError, SpecKind, SpecResolver
from app.specs.loader import AGENT_KEY, InvalidInputError, SkillSpec, SpecRegistry

logger = logging.getLogger(__name__)

router = APIRouter()

SSE_HEADERS = {"Cache-Control": "no-cache, no-transform", "X-Accel-Buffering": "no"}
REJECTED_MESSAGE = "선택한 스킬의 맞춤 프롬프트 생성 요청만 입력할 수 있습니다."
GUIDE_REJECTED_MESSAGE = "선택한 가이드의 맞춤 프롬프트 생성 요청만 입력할 수 있습니다."
UNAVAILABLE_MESSAGE = "일시적으로 프롬프트를 생성할 수 없습니다. 잠시 후 다시 시도해 주세요."


class GeneratePromptRequest(BaseModel):
    inputs: dict[str, Any]


def _registry(request: Request) -> SpecRegistry:
    registry: SpecRegistry = request.app.state.registry
    return registry


def _not_found(kind: SpecKind) -> JSONResponse:
    message = "등록되지 않은 가이드입니다." if kind == "guide" else "등록되지 않은 스킬입니다."
    return JSONResponse(
        status_code=404,
        content={"code": "SPEC_NOT_FOUND", "message": message},
    )


async def _resolve(request: Request, slug: str, kind: SpecKind) -> SkillSpec | JSONResponse:
    resolver: SpecResolver = request.app.state.resolver
    try:
        spec = await resolver.resolve(slug, kind=kind)
    except SkillMetaUnavailableError:
        unavailable = (
            "가이드 정보를 불러오지 못했습니다. 잠시 후 다시 시도해 주세요."
            if kind == "guide"
            else "스킬 정보를 불러오지 못했습니다. 잠시 후 다시 시도해 주세요."
        )
        return JSONResponse(
            status_code=503,
            content={
                "code": "SPEC_UPSTREAM_UNAVAILABLE",
                "message": unavailable,
            },
        )
    return _not_found(kind) if spec is None else spec


def sse_event(event: str, payload: dict[str, Any]) -> str:
    return f"event: {event}\ndata: {json.dumps(payload, ensure_ascii=False)}\n\n"


@router.get("/health")
async def health(request: Request) -> JSONResponse:
    ready = await asyncio.to_thread(request.app.state.store.ready)
    return JSONResponse(
        status_code=200 if ready else 503,
        content={
            "status": "ok" if ready else "degraded",
            "specsLoaded": len(_registry(request)),
            "cacheReady": ready,
        },
    )


async def _handle_get_spec(
    slug: str, request: Request, kind: SpecKind
) -> dict[str, Any] | JSONResponse:
    spec = await _resolve(request, slug, kind)
    if isinstance(spec, JSONResponse):
        return spec
    return spec.public_dict()


async def _handle_generate_prompt(
    slug: str, body: GeneratePromptRequest, request: Request, kind: SpecKind
) -> StreamingResponse | JSONResponse:
    state = request.app.state
    store: SqliteStore = state.store
    limiter: RateLimiter = state.limiter
    nim: NimClient = state.nim
    rejected_message = GUIDE_REJECTED_MESSAGE if kind == "guide" else REJECTED_MESSAGE

    spec = await _resolve(request, slug, kind)
    if isinstance(spec, JSONResponse):
        return spec
    try:
        normalized = spec.normalize_inputs(body.inputs)
    except InvalidInputError as exc:
        return JSONResponse(status_code=400, content={"code": "INVALID_INPUT", "message": str(exc)})

    client_ip = extract_client_ip(request.headers, request.client.host if request.client else None)
    ip_hash = hash_ip(client_ip, state.settings.ip_hash_salt)

    async def log(status: str, model: str | None, latency_ms: int) -> None:
        # 로그 저장 실패가 응답이나 진행 중인 SSE 스트림을 끊으면 안 된다.
        try:
            await store.log(slug, spec.version, status, model, latency_ms, ip_hash, normalized)
        except sqlite3.Error:
            logger.exception("prompt log write failed: %s %s", slug, status)

    cache_key = spec.cache_key(normalized)

    # 캐시 히트는 Rate Limit 을 차감하지 않는다.
    try:
        cached = await store.get(cache_key)
    except sqlite3.Error:
        logger.exception("prompt cache read failed: %s", slug)
        cached = None
    if cached is not None:
        await log("cache_hit", cached.model, 1)

        async def cached_stream() -> AsyncIterator[str]:
            yield sse_event(
                "complete",
                {
                    "prompt": cached.prompt_text,
                    "cached": True,
                    "model": cached.model,
                    "latencyMs": 1,
                },
            )

        return StreamingResponse(
            cached_stream(), media_type="text/event-stream", headers=SSE_HEADERS
        )

    try:
        limiter.check_and_consume(ip_hash)
    except RateLimitedError as exc:
        return JSONResponse(
            status_code=429,
            headers={"Retry-After": str(exc.retry_after_sec)},
            content={
                "code": exc.code,
                "retryAfterSec": exc.retry_after_sec,
                "message": "요청이 많습니다. 잠시 후 다시 시도해 주세요.",
            },
        )

    settings = state.settings
    models = [
        spec.model.primary or settings.nim_primary_model,
        spec.model.fallback or settings.nim_fallback_model,
    ]
    messages = spec.build_messages(normalized)
    prefix = spec.invocation_prefix(normalized)

    async def event_stream() -> AsyncIterator[str]:
        started = time.monotonic()

        def elapsed_ms() -> int:
            return int((time.monotonic() - started) * 1000)

        guard = PrefixGuardrail()
        passed = False
        parts: list[str] = []
        used_model = models[0]
        finish_reasons: list[str] = []
        try:
            async with limiter.upstream_slot():
                # shortcut: 판정 호출은 GLOBAL_RPM 에 안 센다. NIM 429 가 늘면 더 차감한다.
                text_fields = [
                    (f.key, f.label, normalized[f.key])
                    for f in spec.fields
                    if f.type in ("text", "textarea") and f.key != AGENT_KEY and f.key in normalized
                ]
                if text_fields:
                    judge_input = (
                        text_fields[0][2]
                        if len(text_fields) == 1 and text_fields[0][0] == "note"
                        else "\n".join(f"{label}: {value}" for _, label, value in text_fields)
                    )[:600]
                    if not await is_note_relevant(nim, spec, models, judge_input):
                        await log("rejected", used_model, elapsed_ms())
                        yield sse_event(
                            "rejected", {"code": "OUT_OF_SCOPE", "message": rejected_message}
                        )
                        return
                stream = nim.stream_with_fallback(
                    models,
                    messages,
                    spec.model.temperature,
                    spec.model.max_tokens,
                    finish_reasons,
                )
                async with aclosing(stream):
                    async for used_model, delta in stream:
                        verdict, release = guard.feed(delta)
                        if verdict is Verdict.REJECTED:
                            # aclosing 이 업스트림 스트림을 즉시 닫는다.
                            await log("rejected", used_model, elapsed_ms())
                            yield sse_event(
                                "rejected", {"code": "OUT_OF_SCOPE", "message": rejected_message}
                            )
                            return
                        if verdict is Verdict.PASSED:
                            shown = release
                            if not passed:
                                # 거부가 아닌 것이 확정된 뒤에만 접두부를 내보낸다.
                                release = release.lstrip()
                                shown = prefix + release
                                passed = True
                            parts.append(release)
                            yield sse_event("chunk", {"text": shown})

            if not passed and guard.finish() is Verdict.REJECTED:
                await log("rejected", used_model, elapsed_ms())
                yield sse_event("rejected", {"code": "OUT_OF_SCOPE", "message": rejected_message})
                return

            # 클라이언트는 chunk 로 본 텍스트를 complete 의 prompt 로 교체한다.
            body_text = trim_output("".join(parts), allow_empty=spec.brief is not None)
            if body_text is None:
                await log("error", used_model, elapsed_ms())
                yield sse_event(
                    "error", {"code": "UPSTREAM_UNAVAILABLE", "message": UNAVAILABLE_MESSAGE}
                )
                return

            final_text = prefix + spec.with_conditions(body_text, normalized)
            latency = elapsed_ms()
            if "length" not in finish_reasons:
                try:
                    await store.set(
                        cache_key, slug, spec.version, final_text, used_model, CACHE_TTL_SECONDS
                    )
                except sqlite3.Error:
                    logger.exception("prompt cache write failed: %s", slug)
            await log("generated", used_model, latency)
            yield sse_event(
                "complete",
                {"prompt": final_text, "cached": False, "model": used_model, "latencyMs": latency},
            )
        except UpstreamUnavailableError:
            await log("error", used_model, elapsed_ms())
            yield sse_event(
                "error", {"code": "UPSTREAM_UNAVAILABLE", "message": UNAVAILABLE_MESSAGE}
            )

    return StreamingResponse(event_stream(), media_type="text/event-stream", headers=SSE_HEADERS)


@router.get("/v1/skills/{slug}/spec", response_model=None)
async def get_spec(slug: str, request: Request) -> dict[str, Any] | JSONResponse:
    return await _handle_get_spec(slug, request, "skill")


@router.post("/v1/skills/{slug}/generate-prompt", response_model=None)
async def generate_prompt(
    slug: str, body: GeneratePromptRequest, request: Request
) -> StreamingResponse | JSONResponse:
    return await _handle_generate_prompt(slug, body, request, "skill")


@router.get("/v1/guides/{slug}/spec", response_model=None)
async def get_guide_spec(slug: str, request: Request) -> dict[str, Any] | JSONResponse:
    return await _handle_get_spec(slug, request, "guide")


@router.post("/v1/guides/{slug}/generate-prompt", response_model=None)
async def generate_guide_prompt(
    slug: str, body: GeneratePromptRequest, request: Request
) -> StreamingResponse | JSONResponse:
    return await _handle_generate_prompt(slug, body, request, "guide")
