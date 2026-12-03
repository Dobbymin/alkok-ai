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
_SWEEP_INTERVAL = 3_600.0


class RateLimitedError(Exception):
    code = "RATE_LIMITED"

    def __init__(self, retry_after_sec: int) -> None:
        super().__init__(f"rate limited, retry after {retry_after_sec}s")
        self.retry_after_sec = retry_after_sec


def extract_client_ip(headers: Mapping[str, str], fallback: str | None) -> str:
    """Nginx 가 설정한 X-Real-IP 우선, 없으면 소켓 주소."""
    # X-Real-IP 신뢰는 uvicorn 포트가 127.0.0.1 에만 바인딩(Nginx 경유 전용)된다는 전제다.
    real_ip = headers.get("x-real-ip", "").strip()
    return real_ip or fallback or "unknown"


def hash_ip(ip: str, salt: str) -> str:
    return hashlib.sha256(f"{salt}:{ip}".encode()).hexdigest()


def _prune(window: deque[float], now: float, span: float) -> None:
    while window and window[0] <= now - span:
        window.popleft()


def _pruned(windows: dict[str, deque[float]], key: str, now: float, span: float) -> deque[float]:
    """만료분을 걷어낸 window. 비면 키를 제거하며, 없는 키는 만들지 않는다."""
    window = windows.get(key, deque())
    _prune(window, now, span)
    if not window:
        windows.pop(key, None)
    return window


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
        self._last_sweep = clock()
        self._semaphore = asyncio.Semaphore(max_concurrent)

    def check_and_consume(self, ip_hash: str) -> None:
        now = self._clock()
        with self._lock:
            self._sweep(now)
            minute = _pruned(self._ip_minute, ip_hash, now, _MINUTE)
            day = _pruned(self._ip_day, ip_hash, now, _DAY)
            _prune(self._global, now, _MINUTE)

            if len(minute) >= self._ip_per_minute:
                raise RateLimitedError(_retry_after(minute, now, _MINUTE))
            if len(day) >= self._ip_per_day:
                raise RateLimitedError(_retry_after(day, now, _DAY))
            if len(self._global) >= self._global_rpm:
                raise RateLimitedError(_retry_after(self._global, now, _MINUTE))

            minute.append(now)
            day.append(now)
            self._ip_minute[ip_hash] = minute
            self._ip_day[ip_hash] = day
            self._global.append(now)

    def _sweep(self, now: float) -> None:
        """다시 오지 않는 IP 의 키 정리. 키는 요청 때만 늘어나므로 요청 시점에 주기적으로 돈다."""
        if now - self._last_sweep < _SWEEP_INTERVAL:
            return
        self._last_sweep = now
        for windows, span in ((self._ip_minute, _MINUTE), (self._ip_day, _DAY)):
            for key in list(windows):
                _pruned(windows, key, now, span)

    def ip_usage(self, ip_hash: str) -> tuple[int, int]:
        """(최근 1분, 최근 24시간) 차감 횟수."""
        now = self._clock()
        with self._lock:
            minute = _pruned(self._ip_minute, ip_hash, now, _MINUTE)
            day = _pruned(self._ip_day, ip_hash, now, _DAY)
            return len(minute), len(day)

    @asynccontextmanager
    async def upstream_slot(self) -> AsyncIterator[None]:
        async with self._semaphore:
            yield
