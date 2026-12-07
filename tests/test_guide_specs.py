import json
from pathlib import Path
from typing import Any

import httpx
import pytest
from fastapi.testclient import TestClient

from app.cache.sqlite_store import SqliteStore
from app.config import Settings
from app.guardrail.note_judge import JUDGE_MAX_TOKENS
from app.main import create_app
from app.nim.client import NimClient
from app.specs.loader import DEFAULT_SPECS_DIR, SpecRegistry
from tests.conftest import AlkokBeStub

CURATED_GUIDE_SLUGS = (
    "guide-weekly-report-automation",
    "guide-meeting-minutes-action-items",
    "guide-contract-proposal-review",
    "guide-english-business-email",
)

GUIDE_META_WITH_VARS: dict[str, Any] = {
    "slug": "guide-sample-with-vars",
    "title": "샘플 업무 가이드",
    "summary": "메모와 대상을 입력받아 결과를 정리합니다.",
    "prompts": [
        {
            "id": "p1",
            "title": "샘플 요약 프롬프트",
            "variables": ["대상_독자", "원문_메모"],
            "variableExamples": {
                "대상_독자": "팀장",
                "원문_메모": "첫 번째 줄 업무 기록\n두 번째 줄 이슈 사항 정리 내용입니다.",
            },
            "expectedOutput": "구조화된 요약본",
            "tips": "개인정보는 제외하고 입력하세요.",
        }
    ],
}

GUIDE_META_NO_VARS: dict[str, Any] = {
    "slug": "guide-sample-no-vars",
    "title": "변수 없는 가이드",
    "summary": "변수가 없는 가이드 폴백 테스트",
    "prompts": [{"id": "p1", "title": "고정 프롬프트", "variables": []}],
}


def _make_guide_client(
    tmp_path: Path, seen: list[Any], *, reject_judge: bool = False
) -> TestClient:
    def nim_handler(request: httpx.Request) -> httpx.Response:
        body = json.loads(request.content)
        if body.get("max_tokens") == JUDGE_MAX_TOKENS:
            verdict = "NO" if reject_judge else "YES"
            payload = json.dumps({"choices": [{"delta": {"content": verdict}}]})
            return httpx.Response(200, content=f"data: {payload}\n\ndata: [DONE]\n\n".encode())
        seen.append(body["messages"])
        content = "업무 메모를 바탕으로 주간 보고서 초안을 작성해줘.\n조건:"
        payload = json.dumps({"choices": [{"delta": {"content": content}}]})
        return httpx.Response(200, content=f"data: {payload}\n\ndata: [DONE]\n\n".encode())

    settings = Settings(
        ip_hash_salt="test-salt-1234",
        sqlite_db_path=str(tmp_path / "guides.db"),
        _env_file=None,  # type: ignore[call-arg]
    )
    nim = NimClient(
        httpx.AsyncClient(transport=httpx.MockTransport(nim_handler)), "http://nim/v1", "k"
    )
    registry = SpecRegistry.load(DEFAULT_SPECS_DIR)
    return TestClient(
        create_app(settings, registry, SqliteStore(settings.sqlite_db_path), nim)
    )


@pytest.mark.parametrize("slug", CURATED_GUIDE_SLUGS)
def test_curated_guide_specs_are_valid(slug: str) -> None:
    spec = SpecRegistry.load(DEFAULT_SPECS_DIR).get(slug)
    assert spec is not None
    assert spec.skill_kind == "GUIDE"
    assert spec.brief is not None
    assert all(f.key != "agent" for f in spec.fields)
    assert any(f.type == "textarea" for f in spec.fields)
    assert len(spec.presets) >= 2
    assert all(not shot.output.endswith("\n") for shot in spec.few_shots)


def test_guide_spec_curated_and_skill_isolation(
    tmp_path: Path, alkok_be: AlkokBeStub
) -> None:
    client = _make_guide_client(tmp_path, [])
    res = client.get("/v1/guides/guide-weekly-report-automation/spec")
    assert res.status_code == 200
    body = res.json()
    assert body["skillId"] == "guide-weekly-report-automation"
    assert any(f["type"] == "textarea" for f in body["fields"])
    assert alkok_be.calls == []

    # 가이드 수기 스펙이 스킬 엔드포인트에서 잘못 노출되지 않아야 한다.
    skill_res = client.get("/v1/skills/guide-weekly-report-automation/spec")
    assert skill_res.status_code == 404
    assert alkok_be.calls == []


def test_guide_auto_spec_from_variables_and_fallback(
    tmp_path: Path, alkok_be: AlkokBeStub
) -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path.endswith("/guide-sample-with-vars"):
            return httpx.Response(200, json={"data": GUIDE_META_WITH_VARS})
        if request.url.path.endswith("/guide-sample-no-vars"):
            return httpx.Response(200, json={"data": GUIDE_META_NO_VARS})
        return httpx.Response(404)

    alkok_be.handler = handler
    client = _make_guide_client(tmp_path, [])

    res = client.get("/v1/guides/guide-sample-with-vars/spec")
    assert res.status_code == 200
    body = res.json()
    assert body["version"].startswith("guide-auto-1.0.0+")
    assert [f["type"] for f in body["fields"]] == ["text", "textarea", "text"]
    assert [f["label"] for f in body["fields"]] == ["대상 독자", "원문 메모", "추가 요청"]
    assert body["presets"][0]["inputs"]["var_0"] == "팀장"

    fallback_res = client.get("/v1/guides/guide-sample-no-vars/spec")
    assert fallback_res.status_code == 200
    fallback_body = fallback_res.json()
    assert [(f["key"], f["type"]) for f in fallback_body["fields"]] == [
        ("goal", "text"),
        ("context", "textarea"),
        ("note", "text"),
    ]


def test_guide_generate_prompt_preserves_multiline_textarea(tmp_path: Path) -> None:
    seen: list[Any] = []
    client = _make_guide_client(tmp_path, seen)
    res = client.post(
        "/v1/guides/guide-weekly-report-automation/generate-prompt",
        json={
            "inputs": {
                "role": "서비스 운영",
                "audience": "팀장 보고용",
                "workMemo": "- 화: A사 정산 확인\n- 수: CS 42건 정리",
            }
        },
    )
    assert res.status_code == 200
    assert "event: complete" in res.text
    assert "- 이번 주 업무 메모:\\n- 화: A사 정산 확인\\n- 수: CS 42건 정리" in res.text
    assert len(seen) == 1


def test_guide_generate_prompt_rejected_uses_guide_message(tmp_path: Path) -> None:
    client = _make_guide_client(tmp_path, [], reject_judge=True)
    res = client.post(
        "/v1/guides/guide-weekly-report-automation/generate-prompt",
        json={
            "inputs": {
                "role": "서비스 운영",
                "audience": "팀장 보고용",
                "workMemo": "오늘 저녁 메뉴 추천해줘",
            }
        },
    )
    assert res.status_code == 200
    assert "event: rejected" in res.text
    assert "선택한 가이드의 맞춤 프롬프트 생성 요청만 입력할 수 있습니다." in res.text
