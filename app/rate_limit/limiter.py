import asyncio
import hashlib
import math
import threading
import time
from collections import deque
from collections.abc import AsyncIterator, Callable, Mapping
from contextlib import asynccontextmanager

IP_PER_MINUTE = 5
IP_PER_DAY = 30
GLOBAL_RPM = 35
MAX_CONCURRENT_UPSTREAM = 4

_MINUTE = 60.0
_DAY = 86_400.0


class RateLimitedError(Exception):
    code = "RATE_LIMITED"

    def __init__(self, retry_after_sec: int) -> None:
        super().__init__(f"rate limited, retry after {retry_after_sec}s")
        self.retry_after_sec = retry_after_sec


def extract_client_ip(headers: Mapping[str, str], fallback: str | None) -> str:
    """Nginx 가 설정한 X-Real-IP 우선, 없으면 소켓 주소."""
    real_ip = headers.get("x-real-ip", "").strip()
    return real_ip or fallback or "unknown"


def hash_ip(ip: str, salt: str) -> str:
    return hashlib.sha256(f"{salt}:{ip}".encode()).hexdigest()


def _prune(window: deque[float], now: float, span: float) -> None:
    while window and window[0] <= now - span:
        window.popleft()


def _retry_after(window: deque[float], now: float, span: float) -> int:
    return max(1, math.ceil(window[0] + span - now))


class RateLimiter:
    """캐시 미스(실제 NIM 호출) 전용 가드. 캐시 히트 경로에서는 호출하지 않는다."""

    def __init__(
        self,
        ip_per_minute: int = IP_PER_MINUTE,
        ip_per_day: int = IP_PER_DAY,
        global_rpm: int = GLOBAL_RPM,
        max_concurrent: int = MAX_CONCURRENT_UPSTREAM,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        self._ip_per_minute = ip_per_minute
        self._ip_per_day = ip_per_day
        self._global_rpm = global_rpm
        self._clock = clock
        self._lock = threading.Lock()
        self._ip_minute: dict[str, deque[float]] = {}
        self._ip_day: dict[str, deque[float]] = {}
        self._global: deque[float] = deque()
        self._semaphore = asyncio.Semaphore(max_concurrent)

    def check_and_consume(self, ip_hash: str) -> None:
        now = self._clock()
        with self._lock:
            minute = self._ip_minute.setdefault(ip_hash, deque())
            day = self._ip_day.setdefault(ip_hash, deque())
            _prune(minute, now, _MINUTE)
            _prune(day, now, _DAY)
            _prune(self._global, now, _MINUTE)

            if len(minute) >= self._ip_per_minute:
                raise RateLimitedError(_retry_after(minute, now, _MINUTE))
            if len(day) >= self._ip_per_day:
                raise RateLimitedError(_retry_after(day, now, _DAY))
            if len(self._global) >= self._global_rpm:
                raise RateLimitedError(_retry_after(self._global, now, _MINUTE))

            minute.append(now)
            day.append(now)
            self._global.append(now)

    def ip_usage(self, ip_hash: str) -> tuple[int, int]:
        """(최근 1분, 최근 24시간) 차감 횟수."""
        now = self._clock()
        with self._lock:
            minute = self._ip_minute.get(ip_hash, deque())
            day = self._ip_day.get(ip_hash, deque())
            _prune(minute, now, _MINUTE)
            _prune(day, now, _DAY)
            return len(minute), len(day)

    @asynccontextmanager
    async def upstream_slot(self) -> AsyncIterator[None]:
        async with self._semaphore:
            yield
