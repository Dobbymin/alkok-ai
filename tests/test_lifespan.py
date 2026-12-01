import time
from pathlib import Path

import httpx
from fastapi.testclient import TestClient

from app.cache.sqlite_store import SqliteStore
from app.config import Settings
from app.main import create_app
from app.nim.client import NimClient
from app.specs.loader import SpecRegistry


class FakeClock:
    def __init__(self) -> None:
        self.now = 1_000_000.0

    def __call__(self) -> float:
        return self.now


def _wait_until_purged(store: SqliteStore, clock: FakeClock, key: str) -> bool:
    # 시계를 만료 전으로 되돌려 조회: 행이 남아 있으면 hit, 주기 정리로 지워졌으면 None
    deadline = time.monotonic() + 2.0
    while time.monotonic() < deadline:
        clock.now -= 100
        row = store._get(key)
        clock.now += 100
        if row is None:
            return True
        time.sleep(0.02)
    return False


def test_lifespan_purges_periodically_and_closes_resources(
    tmp_path: Path, registry: SpecRegistry
) -> None:
    settings = Settings(
        ip_hash_salt="test-salt-1234",
        sqlite_db_path=str(tmp_path / "unused.db"),
        cache_purge_interval_seconds=0.05,
        _env_file=None,
    )  # type: ignore[call-arg]
    clock = FakeClock()
    store = SqliteStore(str(tmp_path / "c.db"), clock=clock)
    http = httpx.AsyncClient()
    app = create_app(settings, registry, store, NimClient(http, "http://nim", "k"))

    store._set("startup", "s", "1", "p", "m", ttl_seconds=10)
    clock.now += 50
    with TestClient(app):
        assert _wait_until_purged(store, clock, "startup")

        store._set("later", "s", "1", "p", "m", ttl_seconds=10)
        clock.now += 50
        assert _wait_until_purged(store, clock, "later")

    assert not store.ready()
    assert http.is_closed


def test_shutdown_failure_does_not_skip_remaining_cleanup(
    settings: Settings, registry: SpecRegistry, tmp_path: Path
) -> None:
    class BrokenNim(NimClient):
        async def aclose(self) -> None:
            raise RuntimeError("boom")

    store = SqliteStore(str(tmp_path / "c.db"))
    app = create_app(settings, registry, store, BrokenNim(httpx.AsyncClient(), "http://nim", "k"))
    with TestClient(app):
        pass

    assert not store.ready()
