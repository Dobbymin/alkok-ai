from pathlib import Path

import pytest

from app.cache.sqlite_store import (
    LOG_RETENTION_SECONDS,
    SqliteStore,
    make_input_preview,
)


class FakeClock:
    def __init__(self) -> None:
        self.now = 1_000_000.0

    def __call__(self) -> float:
        return self.now


@pytest.fixture
def clock() -> FakeClock:
    return FakeClock()


@pytest.fixture
def store(tmp_path: Path, clock: FakeClock) -> SqliteStore:
    return SqliteStore(str(tmp_path / "nested" / "c.db"), clock=clock)


def test_wal_mode_enabled(store: SqliteStore) -> None:
    assert store.journal_mode() == "wal"
    assert store.ready()


async def test_set_then_get(store: SqliteStore) -> None:
    assert await store.get("k") is None
    await store.set("k", "slug", "1.0.0", "프롬프트", "m1")
    hit = await store.get("k")
    assert hit is not None
    assert (hit.prompt_text, hit.model) == ("프롬프트", "m1")


async def test_ttl_expiry(store: SqliteStore, clock: FakeClock) -> None:
    await store.set("k", "slug", "1.0.0", "p", "m", ttl_seconds=86_400)
    clock.now += 86_399
    assert await store.get("k") is not None
    clock.now += 2
    assert await store.get("k") is None


async def test_purge_expired(store: SqliteStore, clock: FakeClock) -> None:
    await store.set("old", "s", "1", "p", "m", ttl_seconds=10)
    await store.set("new", "s", "1", "p", "m", ttl_seconds=1000)
    clock.now += 11
    assert await store.purge_expired() == 1
    assert await store.get("new") is not None


async def test_purge_removes_logs_past_retention(store: SqliteStore, clock: FakeClock) -> None:
    await store.log("s", "1", "cache_hit", "m", 1, "old", {})
    clock.now += 10
    await store.log("s", "1", "cache_hit", "m", 1, "new", {})
    clock.now += LOG_RETENTION_SECONDS - 11
    await store.purge_expired()
    assert [row[1] for row in store.query_logs()] == ["old", "new"]
    clock.now += 1
    await store.purge_expired()
    assert [row[1] for row in store.query_logs()] == ["new"]


async def test_log_records_status_and_masks_pii(store: SqliteStore) -> None:
    await store.log("s", "1", "generated", "m", 120, "hash", {"note": "a@b.com 01012345678"})
    [(status, ip_hash, preview)] = store.query_logs()
    assert (status, ip_hash) == ("generated", "hash")
    assert "a@b.com" not in preview and "01012345678" not in preview


async def test_log_rejects_unknown_status(store: SqliteStore) -> None:
    with pytest.raises(ValueError):
        await store.log("s", "1", "weird", None, 1, "h", {})


def test_preview_is_length_limited() -> None:
    assert len(make_input_preview({f"k{i}": "x" * 50 for i in range(10)})) <= 120
