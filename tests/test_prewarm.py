import json

import httpx
import pytest

from app.cache.sqlite_store import SqliteStore
from app.config import Settings
from app.nim.client import NimClient
from app.specs.loader import SpecRegistry
from scripts import prewarm_cache


@pytest.mark.parametrize(("reason", "cached"), [("length", 0), ("stop", 1)])
async def test_prewarm_skips_truncated_output(
    monkeypatch: pytest.MonkeyPatch,
    registry: SpecRegistry,
    settings: Settings,
    reason: str,
    cached: int,
) -> None:
    choice = {"delta": {"content": "도와줘.\n조건:\n- 직무: 백엔드"}, "finish_reason": reason}
    body = f"data: {json.dumps({'choices': [choice]})}\n\n".encode()
    transport = httpx.MockTransport(lambda req: httpx.Response(200, content=body))
    http = httpx.AsyncClient(transport=transport)
    nim = NimClient(http, "http://nim.test/v1", "k")
    monkeypatch.setattr(prewarm_cache, "load_settings", lambda: settings)
    monkeypatch.setattr(prewarm_cache, "load_specs", lambda: registry)
    monkeypatch.setattr(prewarm_cache, "make_client", lambda _: (http, nim))

    assert await prewarm_cache.run(None, 0) == 1 - cached

    store = SqliteStore(settings.sqlite_db_path)
    count = store._conn.execute("SELECT COUNT(*) FROM prompt_cache").fetchone()[0]  # noqa: SLF001
    store.close()
    assert count == cached
