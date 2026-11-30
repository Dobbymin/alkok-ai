import json
from pathlib import Path

import httpx
import pytest
from fastapi.testclient import TestClient

import app.main
from app.config import Settings
from app.main import create_app
from app.specs.loader import SpecRegistry

SPEC = {
    "skillId": "skill-demo",
    "version": "1.0.0",
    "title": "데모",
    "description": "데모 스킬",
    "skillSlug": "demo",
    "skillKind": "SKILL",
    "model": {"primary": "p", "fallback": "f", "temperature": 0.2, "maxTokens": 700},
    "fields": [
        {
            "key": "agent",
            "label": "사용 환경",
            "type": "select",
            "required": True,
            "default": "Claude Code",
            "options": ["Claude Code", "Codex", "ChatGPT"],
        },
        {
            "key": "role",
            "label": "직무",
            "type": "select",
            "required": True,
            "default": "백엔드",
            "options": ["백엔드", "프론트엔드"],
        },
        {"key": "note", "label": "메모", "type": "text", "required": False, "maxLength": 10},
    ],
    "presets": [{"label": "기본", "inputs": {"role": "백엔드"}}],
    "systemPrompt": "SECRET-SYSTEM-PROMPT",
    "fewShots": [{"input": "SECRET-INPUT", "output": "SECRET-OUTPUT"}],
}


@pytest.fixture
def specs_dir(tmp_path: Path) -> Path:
    (tmp_path / "skill-demo.json").write_text(
        json.dumps(SPEC, ensure_ascii=False), encoding="utf-8"
    )
    return tmp_path


@pytest.fixture
def registry(specs_dir: Path) -> SpecRegistry:
    return SpecRegistry.load(specs_dir)


@pytest.fixture
def settings(tmp_path: Path) -> Settings:
    return Settings(
        ip_hash_salt="test-salt-1234",
        sqlite_db_path=str(tmp_path / "db" / "test.db"),
        _env_file=None,
    )  # type: ignore[call-arg]


@pytest.fixture
def client(settings: Settings, registry: SpecRegistry) -> TestClient:
    return TestClient(create_app(settings, registry))


class AlkokBeStub:
    """create_app 이 만드는 alkok-be 클라이언트를 대체한다. 기본은 모든 slug 404."""

    def __init__(self) -> None:
        self.calls: list[str] = []
        self.handler = lambda request: httpx.Response(404)

    def __call__(self) -> httpx.AsyncClient:
        def wrapped(request: httpx.Request) -> httpx.Response:
            self.calls.append(request.url.path)
            return self.handler(request)  # type: ignore[no-untyped-call]

        return httpx.AsyncClient(transport=httpx.MockTransport(wrapped))


@pytest.fixture(autouse=True)
def alkok_be(monkeypatch: pytest.MonkeyPatch) -> AlkokBeStub:
    stub = AlkokBeStub()
    monkeypatch.setattr(app.main, "_alkok_be_http", stub)
    return stub
