import asyncio
import json
import sqlite3
from collections.abc import Callable
from pathlib import Path

import httpx
import pytest
from fastapi.testclient import TestClient

from app.cache.sqlite_store import SqliteStore
from app.config import Settings
from app.guardrail.note_judge import JUDGE_MAX_TOKENS
from app.llm.client import LlmClient, LlmEndpoint
from app.main import create_app
from app.specs.loader import SpecRegistry

URL = "/v1/skills/skill-demo/generate-prompt"
BODY = {"inputs": {"role": "백엔드", "note": "45분"}}


def sse_line(delta: str) -> bytes:
    payload = json.dumps({"choices": [{"delta": {"content": delta}}]}, ensure_ascii=False)
    return f"data: {payload}\n\n".encode()


def sse_body(deltas: list[str]) -> bytes:
    lines = [
        "data: " + json.dumps({"choices": [{"delta": {"content": d}}]}, ensure_ascii=False)
        for d in deltas
    ]
    return ("\n\n".join([*lines, "data: [DONE]"]) + "\n\n").encode()


def parse_sse(text: str) -> list[tuple[str, dict[str, object]]]:
    events = []
    for block in text.strip().split("\n\n"):
        event, data = block.split("\n", 1)
        events.append((event.removeprefix("event: "), json.loads(data.removeprefix("data: "))))
    return events


class TrackedStream(httpx.AsyncByteStream):
    def __init__(self, chunks: list[bytes]) -> None:
        self.chunks = chunks
        self.sent = 0
        self.closed = False

    async def __aiter__(self):  # type: ignore[no-untyped-def]
        for chunk in self.chunks:
            self.sent += 1
            yield chunk

    async def aclose(self) -> None:
        self.closed = True


class Env:
    def __init__(  # type: ignore[no-untyped-def]
        self,
        tmp_path: Path,
        registry: SpecRegistry,
        handler: Callable,  # type: ignore[type-arg]
        **overrides,
    ) -> None:
        self.calls: list[str] = []
        self.judged: list[dict] = []  # type: ignore[type-arg]
        self.judge: Callable[[], httpx.Response] = lambda: ok(["YES"])

        async def wrapped(request: httpx.Request) -> httpx.Response:
            body = json.loads(request.content)
            if body["max_tokens"] == JUDGE_MAX_TOKENS:
                self.judged.append(body)
                return self.judge()
            model = body["model"]
            self.calls.append(model)
            result = handler(model, request)
            if asyncio.iscoroutine(result):
                result = await result
            return result  # type: ignore[no-any-return]

        http = httpx.AsyncClient(transport=httpx.MockTransport(wrapped))
        settings = Settings(
            ip_hash_salt="test-salt-1234",
            sqlite_db_path=str(tmp_path / "t.db"),
            _env_file=None,  # type: ignore[call-arg]
            **overrides,
        )
        self.store = SqliteStore(settings.sqlite_db_path)
        llm = LlmClient(http, ttft_timeout=0.1)
        self.client = TestClient(create_app(settings, registry, self.store, llm))


@pytest.fixture
def make_env(tmp_path: Path, registry: SpecRegistry) -> Callable[[Callable], Env]:  # type: ignore[type-arg]
    return lambda handler: Env(tmp_path, registry, handler)


def ok(deltas: list[str]) -> httpx.Response:
    return httpx.Response(200, content=sse_body(deltas))


BODY_TEXT = "면접 준비를 도와줘.\n조건:\n- 직무: 백엔드\n- 메모: 45분"
PROMPT = "/demo " + BODY_TEXT


def test_streams_chunks_complete_and_caches(make_env) -> None:  # type: ignore[no-untyped-def]
    env = make_env(lambda model, req: ok([BODY_TEXT[:4], BODY_TEXT[4:]]))
    res = env.client.post(URL, json=BODY)
    assert res.status_code == 200
    assert res.headers["content-type"].startswith("text/event-stream")
    assert res.headers["cache-control"] == "no-cache, no-transform"
    assert res.headers["x-accel-buffering"] == "no"
    events = parse_sse(res.text)
    assert [e for e, _ in events] == ["chunk", "chunk", "complete"]
    assert events[-1][1]["prompt"] == PROMPT
    assert events[-1][1]["cached"] is False
    assert "".join(str(d["text"]) for e, d in events if e == "chunk") == PROMPT

    again = parse_sse(env.client.post(URL, json=BODY).text)
    assert again == [
        (
            "complete",
            {"prompt": PROMPT, "cached": True, "model": "p", "latencyMs": 1},
        )
    ]
    assert len(env.calls) == 1
    assert [s for s, _, _ in env.store.query_logs()] == ["generated", "cache_hit"]


@pytest.mark.parametrize(
    ("deltas", "last_event"), [([BODY_TEXT], "complete"), (["[OUT_OF_SCOPE]"], "rejected")]
)
def test_sqlite_write_failure_keeps_final_event(  # type: ignore[no-untyped-def]
    make_env, monkeypatch: pytest.MonkeyPatch, deltas: list[str], last_event: str
) -> None:
    env = make_env(lambda model, req: ok(deltas))
    failed: list[str] = []

    def broken(name: str) -> Callable[..., None]:
        def write(*args: object) -> None:
            failed.append(name)
            raise sqlite3.OperationalError("database or disk is full")

        return write

    monkeypatch.setattr(env.store, "_set", broken("set"))
    monkeypatch.setattr(env.store, "_log", broken("log"))
    events = parse_sse(env.client.post(URL, json=BODY).text)
    assert events[-1][0] == last_event
    assert failed == (["set", "log"] if last_event == "complete" else ["log"])


def test_env_models_apply_to_compiled_specs(tmp_path: Path) -> None:
    registry = SpecRegistry.load()
    spec = registry.get("mcp-context7-docs")
    assert spec is not None
    env = Env(
        tmp_path,
        registry,
        lambda model, req: httpx.Response(500) if model == "env-primary" else ok([BODY_TEXT]),
        nim_primary_model="env-primary",
        nim_fallback_model="env-fallback",
    )
    res = env.client.post(
        f"/v1/skills/{spec.skill_id}/generate-prompt", json={"inputs": spec.presets[0].inputs}
    )
    assert res.status_code == 200, res.text
    assert env.calls == ["env-primary", "env-fallback"]


@pytest.mark.parametrize(
    ("agent", "prefix"),
    [("Codex", "$demo "), ("ChatGPT", "demo 스킬을 사용해서 ")],
)
def test_prefix_follows_agent_and_appears_once(make_env, agent: str, prefix: str) -> None:  # type: ignore[no-untyped-def]
    env = make_env(lambda model, req: ok(["\n", BODY_TEXT]))
    body = {"inputs": {**BODY["inputs"], "agent": agent}}
    events = parse_sse(env.client.post(URL, json=body).text)
    assert events[0] == ("chunk", {"text": prefix + BODY_TEXT})
    assert events[-1][1]["prompt"] == prefix + BODY_TEXT
    hit = parse_sse(env.client.post(URL, json=body).text)
    assert hit[0][1]["prompt"] == prefix + BODY_TEXT and hit[0][1]["cached"] is True


def test_user_data_is_isolated_in_last_message(make_env) -> None:  # type: ignore[no-untyped-def]
    seen: list[list[dict[str, str]]] = []

    def handler(model: str, req: httpx.Request) -> httpx.Response:
        seen.append(json.loads(req.content)["messages"])
        return ok([BODY_TEXT])

    env = make_env(handler)
    env.client.post(URL, json={"inputs": {"role": "백엔드", "note": "<b>x</b>"}})
    msgs = seen[0]
    assert msgs[0]["role"] == "system"
    assert msgs[-1]["content"] == "<user_data>\nrole=백엔드 | note=bx/b\n</user_data>"


def test_rejected_closes_upstream_and_not_cached(make_env, registry) -> None:  # type: ignore[no-untyped-def]
    stream = TrackedStream([sse_line("[OUT_OF_SCOPE]")] + [sse_line(f"x{i}") for i in range(50)])
    env = make_env(lambda model, req: httpx.Response(200, stream=stream))
    res = env.client.post(URL, json=BODY)
    events = parse_sse(res.text)
    assert [e for e, _ in events] == ["rejected"]
    assert events[0][1]["code"] == "OUT_OF_SCOPE"
    assert "demo" not in res.text  # 거부 시 접두부 미출력
    assert stream.closed
    assert stream.sent < len(stream.chunks)
    spec = registry.get("skill-demo")
    assert spec is not None
    key = spec.cache_key(spec.normalize_inputs(BODY["inputs"]))
    assert env.store._get(key) is None  # noqa: SLF001
    assert [s for s, _, _ in env.store.query_logs()] == ["rejected"]
    # 동일 입력 재요청 시 캐시 미스 → 다시 업스트림 호출
    env.client.post(URL, json=BODY)
    assert len(env.calls) == 2


@pytest.mark.parametrize("failure", ["429", "slow"])
def test_fallback_on_429_or_slow_ttft(make_env, failure: str) -> None:  # type: ignore[no-untyped-def]
    async def handler(model: str, req: httpx.Request) -> httpx.Response:
        if model == "p":
            if failure == "429":
                return httpx.Response(429)
            await asyncio.sleep(0.5)
        return ok([BODY_TEXT])

    env = make_env(handler)
    events = parse_sse(env.client.post(URL, json=BODY).text)
    assert events[-1][0] == "complete"
    assert events[-1][1]["model"] == "f"
    assert env.calls == ["p", "f"]


def test_all_models_fail_returns_upstream_unavailable(make_env) -> None:  # type: ignore[no-untyped-def]
    env = make_env(lambda model, req: httpx.Response(500))
    events = parse_sse(env.client.post(URL, json=BODY).text)
    assert events == [
        (
            "error",
            {
                "code": "UPSTREAM_UNAVAILABLE",
                "message": "일시적으로 프롬프트를 생성할 수 없습니다. 잠시 후 다시 시도해 주세요.",
            },
        )
    ]
    assert [s for s, _, _ in env.store.query_logs()] == ["error"]


def test_cache_hit_works_during_outage(make_env) -> None:  # type: ignore[no-untyped-def]
    state = {"fail": False}

    def handler(model: str, req: httpx.Request) -> httpx.Response:
        return httpx.Response(500) if state["fail"] else ok([BODY_TEXT])

    env = make_env(handler)
    env.client.post(URL, json=BODY)
    state["fail"] = True
    events = parse_sse(env.client.post(URL, json=BODY).text)
    assert events[0][0] == "complete" and events[0][1]["cached"] is True


def test_validation_and_unknown_slug(make_env) -> None:  # type: ignore[no-untyped-def]
    env = make_env(lambda model, req: ok(["x"]))
    bad = env.client.post(URL, json={"inputs": {"role": "해커"}})
    assert bad.status_code == 400 and bad.json()["code"] == "INVALID_INPUT"
    missing = env.client.post("/v1/skills/nope/generate-prompt", json=BODY)
    assert missing.status_code == 404 and missing.json()["code"] == "SPEC_NOT_FOUND"
    assert env.calls == []


def test_rate_limited_after_five_misses_but_hits_still_served(make_env) -> None:  # type: ignore[no-untyped-def]
    env = make_env(lambda model, req: ok([BODY_TEXT]))
    env.client.post(URL, json=BODY)
    for i in range(4):
        env.client.post(URL, json={"inputs": {"role": "백엔드", "note": f"n{i}"}})
    limited = env.client.post(URL, json={"inputs": {"role": "백엔드", "note": "extra"}})
    assert limited.status_code == 429
    body = limited.json()
    assert body["code"] == "RATE_LIMITED" and body["retryAfterSec"] >= 1
    assert limited.headers["retry-after"] == str(body["retryAfterSec"])
    hit = parse_sse(env.client.post(URL, json=BODY).text)
    assert hit[0][1]["cached"] is True


def cached_prompts(env: Env) -> int:
    return int(env.store._conn.execute("SELECT COUNT(*) FROM prompt_cache").fetchone()[0])  # noqa: SLF001


def test_leaked_tail_is_trimmed_from_final_event_and_cache(make_env) -> None:  # type: ignore[no-untyped-def]
    env = make_env(lambda model, req: ok([BODY_TEXT, "\n\n**면접 시작**\n질문"]))
    assert parse_sse(env.client.post(URL, json=BODY).text)[-1][1]["prompt"] == PROMPT
    hit = parse_sse(env.client.post(URL, json=BODY).text)
    assert hit[0][1]["prompt"] == PROMPT and hit[0][1]["cached"] is True


def test_missing_conditions_is_error_and_not_cached(make_env) -> None:  # type: ignore[no-untyped-def]
    env = make_env(lambda model, req: ok(["본문"]))
    assert parse_sse(env.client.post(URL, json=BODY).text)[-1][0] == "error"
    assert cached_prompts(env) == 0
    assert [s for s, _, _ in env.store.query_logs()] == ["error"]


@pytest.mark.parametrize("separate", [True, False])
def test_length_truncated_output_is_served_but_not_cached(make_env, separate: bool) -> None:  # type: ignore[no-untyped-def]
    last = {"delta": {} if separate else {"content": " 끝"}, "finish_reason": "length"}
    body = sse_line(BODY_TEXT) + f"data: {json.dumps({'choices': [last]})}\n\n".encode()
    env = make_env(lambda model, req: httpx.Response(200, content=body))
    assert parse_sse(env.client.post(URL, json=BODY).text)[-1][0] == "complete"
    assert cached_prompts(env) == 0


async def test_finish_reasons_are_isolated_per_fallback_attempt(caplog) -> None:  # type: ignore[no-untyped-def]
    def handler(req: httpx.Request) -> httpx.Response:
        primary = json.loads(req.content)["model"] == "p"
        choice = {"delta": {} if primary else {"content": "ok"}}
        choice["finish_reason"] = "length" if primary else "stop"  # type: ignore[assignment]
        return httpx.Response(200, content=f"data: {json.dumps({'choices': [choice]})}\n\n")

    http = httpx.AsyncClient(transport=httpx.MockTransport(handler))
    llm = LlmClient(http)
    reasons: list[str] = []
    endpoints = [
        LlmEndpoint("http://nim.test/v1", "secret-key", "p"),
        LlmEndpoint("http://nim.test/v1", "secret-key", "f"),
    ]
    out = [x async for x in llm.stream_with_fallback(endpoints, [], finish_reasons=reasons)]
    assert out == [("f", "ok")]
    assert reasons == ["stop"]
    assert "LLM model p failed: empty stream" in caplog.text
    assert "secret-key" not in caplog.text


@pytest.mark.parametrize(
    "frame",
    [
        "null",
        "[]",
        '"text"',
        '{"choices": {"a": 1}}',
        '{"choices": 1}',
        '{"choices": [null]}',
        '{"choices": ["x"]}',
        '{"choices": [{"delta": "x"}]}',
        '{"choices": [{"delta": {"content": 1}}]}',
    ],
)
def test_malformed_frame_is_skipped(make_env, frame: str) -> None:  # type: ignore[no-untyped-def]
    body = f"data: {frame}\n\n".encode() + sse_body([BODY_TEXT])
    env = make_env(lambda model, req: httpx.Response(200, content=body))
    assert parse_sse(env.client.post(URL, json=BODY).text)[-1][1]["prompt"] == PROMPT


@pytest.mark.parametrize("answer", ["NO", "잘 모르겠음"])
def test_irrelevant_note_is_rejected_before_generation(make_env, answer: str) -> None:  # type: ignore[no-untyped-def]
    env = make_env(lambda model, req: ok([BODY_TEXT]))
    env.judge = lambda: ok([answer])
    events = parse_sse(env.client.post(URL, json=BODY).text)
    assert [e for e, _ in events] == ["rejected"]
    assert events[0][1]["code"] == "OUT_OF_SCOPE"
    assert env.calls == [] and cached_prompts(env) == 0
    assert [s for s, _, _ in env.store.query_logs()] == ["rejected"]


def test_judge_call_is_isolated_and_only_for_note(make_env) -> None:  # type: ignore[no-untyped-def]
    env = make_env(lambda model, req: ok([BODY_TEXT]))
    env.client.post(URL, json={"inputs": {"role": "백엔드"}})
    assert env.judged == []
    env.client.post(URL, json={"inputs": {"role": "백엔드", "note": "<b>x</b>"}})
    (sent,) = env.judged
    assert sent["temperature"] == 0
    assert sent["messages"][-1]["content"] == "<note>bx/b</note>"
    env.client.post(URL, json={"inputs": {"role": "백엔드", "note": "<b>x</b>"}})
    assert len(env.judged) == 1  # 캐시 히트는 판정하지 않는다


def test_judge_outage_is_error_without_generation(make_env) -> None:  # type: ignore[no-untyped-def]
    env = make_env(lambda model, req: ok([BODY_TEXT]))
    env.judge = lambda: httpx.Response(500)
    events = parse_sse(env.client.post(URL, json=BODY).text)
    assert [e for e, _ in events] == ["error"]
    assert env.calls == [] and cached_prompts(env) == 0


def test_condition_list_is_built_from_inputs_not_model(make_env) -> None:  # type: ignore[no-untyped-def]
    drifted = "면접 준비를 도와줘.\n조건:\n- 인증: 해당 없음\n- 직무: 백엔"
    env = make_env(lambda model, req: ok([drifted]))
    events = parse_sse(env.client.post(URL, json=BODY).text)
    assert events[-1][1]["prompt"] == PROMPT
    assert parse_sse(env.client.post(URL, json=BODY).text)[0][1]["prompt"] == PROMPT


@pytest.mark.parametrize(
    ("deltas", "events_kind"),
    [(["요청해줘.\n조건:\n- x"], ["chunk", "complete"]), (["[OUT_OF_SCOPE]"], ["rejected"])],
)
def test_brief_spec_attaches_template_only_when_passed(  # type: ignore[no-untyped-def]
    tmp_path: Path, deltas: list[str], events_kind: list[str]
) -> None:
    registry = SpecRegistry.load()
    spec = registry.get("skill-technical-job-search")
    assert spec is not None and spec.brief is not None
    env = Env(tmp_path, registry, lambda model, req: ok(deltas))
    res = env.client.post(f"/v1/skills/{spec.skill_id}/generate-prompt", json={"inputs": {}})
    events = parse_sse(res.text)
    assert [e for e, _ in events] == events_kind
    if events_kind[0] == "rejected":
        assert "커리어 코치" not in res.text
        return
    role = spec.brief.sections["공고 분석"].role
    assert events[0][1]["text"] == f"{role} 요청해줘.\n조건:\n- x"
    prompt = str(events[-1][1]["prompt"])
    assert prompt.startswith(f"{role} 요청해줘.\n\n수행 절차:\n1. ")
    assert prompt.endswith("원문을 붙여 달라고 말해줘.")


class _WaitingStream(httpx.AsyncByteStream):
    def __init__(self) -> None:
        self.started = asyncio.Event()
        self.closed = False

    async def __aiter__(self):  # type: ignore[no-untyped-def]
        self.started.set()
        await asyncio.sleep(10)
        yield b""

    async def aclose(self) -> None:
        self.closed = True


@pytest.mark.parametrize("mode", ["aclose", "cancel"])
async def test_ttft_wait_abort_closes_upstream_stream(mode: str) -> None:
    stream = _WaitingStream()
    http = httpx.AsyncClient(
        transport=httpx.MockTransport(lambda req: httpx.Response(200, stream=stream))
    )
    llm = LlmClient(http, ttft_timeout=5.0)
    gen = llm.stream_with_fallback([LlmEndpoint("http://nim.test/v1", "key", "p")], [])

    task = asyncio.create_task(anext(gen))
    await stream.started.wait()
    if mode == "aclose":
        task.cancel()
        with pytest.raises(asyncio.CancelledError):
            await task
        await gen.aclose()
    else:
        task.cancel()
        with pytest.raises(asyncio.CancelledError):
            await task
    assert stream.closed
    await llm.aclose()


def test_sqlite_read_failure_falls_back_to_nim(  # type: ignore[no-untyped-def]
    make_env, monkeypatch: pytest.MonkeyPatch
) -> None:
    env = make_env(lambda model, req: ok([BODY_TEXT]))

    def broken_get(key: str) -> object:
        raise sqlite3.OperationalError("database is locked")

    monkeypatch.setattr(env.store, "_get", broken_get)
    res = env.client.post(URL, json=BODY)
    assert res.status_code == 200
    events = parse_sse(res.text)
    assert events[-1][0] == "complete"
    assert events[-1][1]["prompt"] == PROMPT


def test_irrelevant_non_note_text_field_is_rejected_before_generation(  # type: ignore[no-untyped-def]
    tmp_path: Path,
) -> None:
    registry = SpecRegistry.load()
    env = Env(tmp_path, registry, lambda model, req: ok([BODY_TEXT]))
    env.judge = lambda: ok(["NO"])
    res = env.client.post(
        "/v1/skills/skill-fire-your-seo-agency/generate-prompt",
        json={"inputs": {"lane": "5레인 전체 진단", "site": "오늘 저녁 메뉴 추천해줘"}},
    )
    events = parse_sse(res.text)
    assert [e for e, _ in events] == ["rejected"]
    assert events[0][1]["code"] == "OUT_OF_SCOPE"
    assert len(env.judged) == 1
    assert "대상 도메인·URL: 오늘 저녁 메뉴 추천해줘" in env.judged[0]["messages"][-1]["content"]
    assert env.calls == []
    assert cached_prompts(env) == 0


def test_select_only_inputs_skip_judge(tmp_path: Path) -> None:  # type: ignore[no-untyped-def]
    registry = SpecRegistry.load()
    env = Env(tmp_path, registry, lambda model, req: ok(["사이트를 점검해줘.\n조건:"]))
    res = env.client.post(
        "/v1/skills/skill-fire-your-seo-agency/generate-prompt",
        json={"inputs": {"lane": "5레인 전체 진단"}},
    )
    events = parse_sse(res.text)
    assert events[-1][0] == "complete"
    assert env.judged == []


@pytest.mark.parametrize("failure", ["429", "slow"])
async def test_multi_provider_fallback_switches_endpoint_and_schema(failure: str) -> None:
    seen: list[tuple[str, str | None, dict[str, object]]] = []

    async def handler(request: httpx.Request) -> httpx.Response:
        body = json.loads(request.content)
        seen.append((str(request.url), request.headers.get("authorization"), body))
        if "integrate.api.nvidia.com" in str(request.url):
            if failure == "429":
                return httpx.Response(429)
            await asyncio.sleep(0.3)
        return ok(["ok"])

    settings = Settings(
        ip_hash_salt="test-salt-1234",
        llm_primary_base_url="https://integrate.api.nvidia.com/v1",
        llm_primary_api_key="key-primary",
        llm_primary_model="nvidia/nemotron-3.5-lightning-30b-a3b",
        llm_fallback_base_url="https://generativelanguage.googleapis.com/v1beta/openai",
        llm_fallback_api_key="key-gemini",
        llm_fallback_model="gemini-2.5-flash-lite",
        _env_file=None,  # type: ignore[call-arg]
    )
    endpoints = settings.llm_endpoints()
    http = httpx.AsyncClient(transport=httpx.MockTransport(handler))
    llm = LlmClient(http, ttft_timeout=0.05)
    out = [
        x async for x in llm.stream_with_fallback(endpoints, [{"role": "user", "content": "hi"}])
    ]
    await llm.aclose()

    assert out == [("gemini-2.5-flash-lite", "ok")]
    assert len(seen) == 2
    p_url, p_auth, p_body = seen[0]
    fb_url, fb_auth, fb_body = seen[1]
    assert p_url == "https://integrate.api.nvidia.com/v1/chat/completions"
    assert p_auth == "Bearer key-primary"
    assert "chat_template_kwargs" in p_body
    assert fb_url == "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions"
    assert fb_auth == "Bearer key-gemini"
    assert "chat_template_kwargs" not in fb_body


def test_legacy_nim_settings_remain_compatible() -> None:
    settings = Settings(
        ip_hash_salt="test-salt-1234",
        nvidia_api_key="legacy-key",
        nim_primary_model="legacy-primary",
        nim_fallback_model="legacy-fallback",
        _env_file=None,  # type: ignore[call-arg]
    )
    primary, fallback = settings.llm_endpoints()
    assert primary == LlmEndpoint(
        base_url="https://integrate.api.nvidia.com/v1",
        api_key="legacy-key",
        model="legacy-primary",
        extra_body={"chat_template_kwargs": {"enable_thinking": False}},
    )
    assert fallback == LlmEndpoint(
        base_url="https://integrate.api.nvidia.com/v1",
        api_key="legacy-key",
        model="legacy-fallback",
        extra_body={"chat_template_kwargs": {"enable_thinking": False}},
    )


def test_separate_fallback_provider_needs_key_and_ignores_spec_model() -> None:
    url = "https://generativelanguage.googleapis.com/v1beta/openai"
    no_key = Settings(
        _env_file=None, ip_hash_salt="test-salt-123", nvidia_api_key="nv", llm_fallback_base_url=url
    )
    assert no_key.llm_endpoints()[1].api_key == "nv"
    assert "googleapis" not in no_key.llm_endpoints()[1].base_url

    with_key = Settings(
        _env_file=None,
        ip_hash_salt="test-salt-123",
        llm_fallback_base_url=url,
        llm_fallback_api_key="g",
    )
    assert with_key.llm_endpoints(fallback_model="nim-only")[1].model == "gemini-2.5-flash-lite"
