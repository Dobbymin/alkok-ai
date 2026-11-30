import json
from pathlib import Path
from typing import Any

import httpx
import pytest
from fastapi.testclient import TestClient

from app.cache.sqlite_store import SqliteStore
from app.config import Settings
from app.main import create_app
from app.nim.client import NimClient
from app.specs.auto import (
    OUT_OF_SCOPE,
    SkillMetaUnavailableError,
    SpecResolver,
    build_auto_spec,
)
from app.specs.loader import SpecRegistry
from tests.conftest import AlkokBeStub

META: dict[str, Any] = {
    "slug": "skill-new",
    "title": "새 스킬",
    "summary": "새로운 일을 돕는 스킬",
    "overview": "개요 설명",
    "useCases": ["보고서 초안 만들기", "회의록 요약"],
    "workflowSteps": [
        {"step": 1, "title": "수집", "description": "자료를 모은다"},
        {"step": 2, "title": "정리", "description": "핵심을 뽑는다"},
    ],
    "expectedOutputs": [{"order": "1", "title": "요약 문서", "description": "..."}],
    "skillSlug": "new-skill",
    "skillKind": "SKILL",
}


def be_ok(meta: dict[str, Any] = META) -> httpx.Response:
    return httpx.Response(200, json={"data": meta})


def nim_ok(request: httpx.Request) -> httpx.Response:
    content = "보고서를 써줘.\n조건:\n- 목표 또는 필요한 상황: 주간 보고서 작성"
    payload = json.dumps({"choices": [{"delta": {"content": content}}]})
    return httpx.Response(200, content=f"data: {payload}\n\ndata: [DONE]\n\n".encode())


def make_client(tmp_path: Path, registry: SpecRegistry, seen: list[Any]) -> TestClient:
    def nim_handler(request: httpx.Request) -> httpx.Response:
        seen.append(json.loads(request.content)["messages"])
        return nim_ok(request)

    settings = Settings(
        ip_hash_salt="test-salt-1234",
        sqlite_db_path=str(tmp_path / "t.db"),
        _env_file=None,  # type: ignore[call-arg]
    )
    nim = NimClient(
        httpx.AsyncClient(transport=httpx.MockTransport(nim_handler)), "http://nim/v1", "k"
    )
    return TestClient(create_app(settings, registry, SqliteStore(settings.sqlite_db_path), nim))


def test_unregistered_slug_spec_from_alkok_be(client: TestClient, alkok_be: AlkokBeStub) -> None:
    alkok_be.handler = lambda request: be_ok()
    res = client.get("/v1/skills/skill-new/spec")
    assert res.status_code == 200
    body = res.json()
    assert body["title"] == "새 스킬"
    assert body["version"].startswith("auto-1.2.1+")
    assert [f["key"] for f in body["fields"]] == ["agent", "goal", "context", "note"]
    assert all(f["type"] == "text" and f["maxLength"] for f in body["fields"][1:])
    assert body["presets"][0]["inputs"] == {"goal": "보고서 초안 만들기"}
    assert "systemPrompt" not in body and "fewShots" not in body
    assert alkok_be.calls == ["/api/v1/skills/skill-new"]

    client.get("/v1/skills/skill-new/spec")
    assert len(alkok_be.calls) == 1  # TTL 캐시 히트


def test_unregistered_slug_generate_prompt(
    tmp_path: Path, registry: SpecRegistry, alkok_be: AlkokBeStub
) -> None:
    alkok_be.handler = lambda request: be_ok()
    seen: list[Any] = []
    client = make_client(tmp_path, registry, seen)
    res = client.post(
        "/v1/skills/skill-new/generate-prompt", json={"inputs": {"goal": "주간 보고서 작성"}}
    )
    assert res.status_code == 200
    assert "event: complete" in res.text
    assert "/new-skill 보고서를 써줘." in res.text
    system, shot_in, shot_out, noted_in, noted_out, attack_in, attack_out, *rest = seen[0]
    off_in, off_out, user = rest
    assert "직접 수행하지 않는다" in system["content"] and "조건:" in system["content"]
    assert "[역할 지정]" not in system["content"] and "수집" not in system["content"]
    assert "note=" in noted_in["content"] and "\n조건:\n- " in noted_out["content"]
    assert "new-skill" not in shot_out["content"]
    assert attack_out["content"] == OUT_OF_SCOPE and "note=" in attack_in["content"]
    assert off_out["content"] == OUT_OF_SCOPE and "저녁 메뉴" in off_in["content"]
    assert "목록에 옮겨 적지 말고" in system["content"]
    assert shot_in["content"] == "goal=보고서 초안 만들기"
    assert user["content"] == "<user_data>\ngoal=주간 보고서 작성\n</user_data>"


@pytest.mark.parametrize(
    ("meta", "prefix"),
    [
        ({}, "/skill-new "),  # skillSlug·skillKind 가 없으면 slug, SKILL
        ({"skillKind": "MCP", "title": "GitHub MCP (연동 MCP)"}, "GitHub MCP(커넥터)를 사용해서 "),
    ],
)
def test_auto_invocation_prefix(meta: dict[str, Any], prefix: str) -> None:
    spec = build_auto_spec("skill-new", meta)
    assert spec.invocation_prefix(spec.normalize_inputs({"goal": "x"})) == prefix


@pytest.mark.parametrize(
    ("goal", "label"),
    [
        ("가" * 20, "가" * 20),  # 한도 이내는 그대로
        ("가" * 21, "가" * 19 + "…"),  # 공백이 없으면 글자 단위
        ("가" * 19 + " 나다", "가" * 19 + "…"),  # 단어가 한도 직전에서 끝남
        ("가" * 10 + " " + "나" * 15, "가" * 10 + "…"),  # 걸친 단어는 버림
        ("가" * 10 + ", " + "나" * 15, "가" * 10 + "…"),
    ],
)
def test_preset_label_cuts_at_word_boundary(goal: str, label: str) -> None:
    preset = build_auto_spec("skill-new", {**META, "useCases": [goal]}).presets[0]
    assert preset.label == label and preset.inputs == {"goal": goal}


@pytest.mark.parametrize(
    "meta",
    [{**META, "title": "도구 (문서 편집 스킬)"}, {"title": "도구 (문서 편집 스킬)"}],
)
def test_auto_wording_has_no_duplicate_or_raw_particle(meta: dict[str, Any]) -> None:
    spec = build_auto_spec("skill-new", meta)
    text = "\n".join(
        [spec.system_prompt, *(s.output for s in spec.few_shots), *(p.label for p in spec.presets)]
    )
    assert "을(를)" not in text
    assert "스킬) 스킬" not in text and "스킬)' 스킬" not in text


def test_registered_spec_wins_without_calling_alkok_be(
    client: TestClient, alkok_be: AlkokBeStub
) -> None:
    alkok_be.handler = lambda request: be_ok()
    assert client.get("/v1/skills/skill-demo/spec").json()["version"] == "1.0.0"
    assert alkok_be.calls == []


def test_alkok_be_404_is_spec_not_found(client: TestClient, alkok_be: AlkokBeStub) -> None:
    res = client.get("/v1/skills/skill-gone/spec")
    assert res.status_code == 404 and res.json()["code"] == "SPEC_NOT_FOUND"
    assert client.get("/v1/skills/BAD..slug/spec").status_code == 404
    assert alkok_be.calls == ["/api/v1/skills/skill-gone"]  # 잘못된 slug 는 조회하지 않음


def _raise_timeout(request: httpx.Request) -> httpx.Response:
    raise httpx.ReadTimeout("slow", request=request)


@pytest.mark.parametrize(
    "handler",
    [
        lambda request: httpx.Response(502),
        lambda request: httpx.Response(200, text="not json"),
        _raise_timeout,
    ],
)
def test_alkok_be_failure_is_503(client: TestClient, alkok_be: AlkokBeStub, handler: Any) -> None:
    alkok_be.handler = handler
    for res in (
        client.get("/v1/skills/skill-new/spec"),
        client.post("/v1/skills/skill-new/generate-prompt", json={"inputs": {"goal": "x"}}),
    ):
        assert res.status_code == 503
        assert res.json()["code"] == "SPEC_UPSTREAM_UNAVAILABLE"


async def test_resolver_serves_stale_on_failure_and_versions_by_content(
    registry: SpecRegistry,
) -> None:
    state: dict[str, Any] = {"now": 0.0, "response": be_ok()}

    def handler(request: httpx.Request) -> httpx.Response:
        response: httpx.Response | None = state["response"]
        if response is None:
            raise httpx.ConnectError("down", request=request)
        return response

    resolver = SpecResolver(
        registry,
        httpx.AsyncClient(transport=httpx.MockTransport(handler)),
        "http://be/api/v1",
        ttl_seconds=10,
        clock=lambda: state["now"],
    )
    first = await resolver.resolve("skill-new")
    assert first is not None

    state.update(now=11.0, response=None)
    assert await resolver.resolve("skill-new") is first  # 만료됐지만 장애 중이라 유지

    with pytest.raises(SkillMetaUnavailableError):
        await resolver.resolve("skill-other")

    state["response"] = be_ok({**META, "summary": "바뀐 요약"})
    changed = await resolver.resolve("skill-new")
    assert changed is not None and changed.version != first.version
    await resolver.aclose()
