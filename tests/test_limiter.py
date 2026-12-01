import asyncio
from pathlib import Path

import pytest

from app.cache.sqlite_store import SqliteStore
from app.rate_limit.limiter import (
    RateLimitedError,
    RateLimiter,
    extract_client_ip,
    hash_ip,
)


class FakeClock:
    def __init__(self) -> None:
        self.now = 0.0

    def __call__(self) -> float:
        return self.now


def test_extract_ip_prefers_x_real_ip() -> None:
    assert extract_client_ip({"x-real-ip": " 1.2.3.4 "}, "10.0.0.1") == "1.2.3.4"
    assert extract_client_ip({}, "10.0.0.1") == "10.0.0.1"
    assert extract_client_ip({}, None) == "unknown"


def test_hash_ip_salted_and_stable() -> None:
    a = hash_ip("1.2.3.4", "salt-a")
    assert a == hash_ip("1.2.3.4", "salt-a")
    assert a != hash_ip("1.2.3.4", "salt-b")
    assert "1.2.3.4" not in a


def test_ip_minute_limit_with_retry_after() -> None:
    clock = FakeClock()
    limiter = RateLimiter(clock=clock)
    for _ in range(5):
        limiter.check_and_consume("ip")
    with pytest.raises(RateLimitedError) as exc:
        limiter.check_and_consume("ip")
    assert exc.value.code == "RATE_LIMITED"
    assert exc.value.retry_after_sec == 60
    clock.now += 61
    limiter.check_and_consume("ip")


def test_ip_daily_limit() -> None:
    clock = FakeClock()
    limiter = RateLimiter(clock=clock)
    for _ in range(30):
        limiter.check_and_consume("ip")
        clock.now += 61
    with pytest.raises(RateLimitedError) as exc:
        limiter.check_and_consume("ip")
    assert exc.value.retry_after_sec > 60
    limiter.check_and_consume("other")


def test_global_rpm_limit_across_ips() -> None:
    limiter = RateLimiter(clock=FakeClock())
    for i in range(35):
        limiter.check_and_consume(f"ip{i}")
    with pytest.raises(RateLimitedError):
        limiter.check_and_consume("fresh")
    assert limiter.ip_usage("fresh") == (0, 0)


def test_rejected_and_usage_lookups_leave_no_keys() -> None:
    clock = FakeClock()
    limiter = RateLimiter(global_rpm=1, clock=clock)
    limiter.check_and_consume("ip")
    with pytest.raises(RateLimitedError):
        limiter.check_and_consume("fresh")
    assert limiter.ip_usage("never") == (0, 0)
    assert set(limiter._ip_minute) == set(limiter._ip_day) == {"ip"}

    clock.now += 86_401
    assert limiter.ip_usage("ip") == (0, 0)
    assert not limiter._ip_minute and not limiter._ip_day


def test_rejected_request_drops_expired_minute_key() -> None:
    clock = FakeClock()
    limiter = RateLimiter(ip_per_day=1, clock=clock)
    limiter.check_and_consume("ip")
    clock.now += 61
    with pytest.raises(RateLimitedError):
        limiter.check_and_consume("ip")
    assert "ip" not in limiter._ip_minute
    assert "ip" in limiter._ip_day


def test_sweep_drops_keys_of_ips_that_never_return() -> None:
    clock = FakeClock()
    limiter = RateLimiter(clock=clock)
    limiter.check_and_consume("gone")
    clock.now += 3_600
    limiter.check_and_consume("a")
    assert set(limiter._ip_minute) == {"a"}
    assert set(limiter._ip_day) == {"gone", "a"}

    clock.now += 86_400
    limiter.check_and_consume("b")
    assert set(limiter._ip_minute) == set(limiter._ip_day) == {"b"}


async def test_semaphore_caps_concurrency() -> None:
    limiter = RateLimiter(max_concurrent=2)
    active = peak = 0

    async def work() -> None:
        nonlocal active, peak
        async with limiter.upstream_slot():
            active += 1
            peak = max(peak, active)
            await asyncio.sleep(0.01)
            active -= 1

    await asyncio.gather(*(work() for _ in range(6)))
    assert peak == 2


async def test_cache_hit_does_not_consume_ip_bucket(tmp_path: Path) -> None:
    """라우트(#4)와 동일한 순서: 캐시 조회 → 미스일 때만 check_and_consume."""
    store = SqliteStore(str(tmp_path / "c.db"))
    limiter = RateLimiter(clock=FakeClock())

    async def request(key: str) -> str:
        if await store.get(key) is not None:
            return "hit"
        limiter.check_and_consume("ip")
        await store.set(key, "s", "1", "p", "m")
        return "miss"

    assert await request("k") == "miss"
    for _ in range(20):
        assert await request("k") == "hit"
    assert limiter.ip_usage("ip") == (1, 1)
