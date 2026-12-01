import asyncio
import re
import sqlite3
import threading
import time
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

CACHE_TTL_SECONDS = 86_400
LOG_RETENTION_SECONDS = 30 * 86_400
_PREVIEW_MAX = 120
_VALUE_MAX = 30

_EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
_LONG_DIGITS = re.compile(r"\d{4,}")

_SCHEMA = """
CREATE TABLE IF NOT EXISTS prompt_cache (
  cache_key TEXT PRIMARY KEY,
  skill_slug TEXT NOT NULL,
  spec_version TEXT NOT NULL,
  prompt_text TEXT NOT NULL,
  model TEXT NOT NULL,
  created_at INTEGER NOT NULL,
  expires_at INTEGER NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_prompt_cache_expires ON prompt_cache(expires_at);

CREATE TABLE IF NOT EXISTS prompt_logs (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  skill_slug TEXT NOT NULL,
  spec_version TEXT NOT NULL,
  status TEXT NOT NULL,
  model TEXT,
  latency_ms INTEGER NOT NULL,
  ip_hash TEXT NOT NULL,
  input_preview TEXT NOT NULL,
  created_at INTEGER NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_prompt_logs_created ON prompt_logs(created_at);
"""

LOG_STATUSES = frozenset({"cache_hit", "generated", "rejected", "error"})


@dataclass(frozen=True)
class CachedPrompt:
    prompt_text: str
    model: str


def make_input_preview(normalized: dict[str, str]) -> str:
    """로그용 입력 요약. 값 길이 제한 + 이메일·긴 숫자열 마스킹으로 PII 저장을 피한다."""
    parts: list[str] = []
    for key, value in normalized.items():
        masked = _LONG_DIGITS.sub("#", _EMAIL.sub("<email>", value))
        parts.append(f"{key}={masked[:_VALUE_MAX]}")
    return " | ".join(parts)[:_PREVIEW_MAX]


class SqliteStore:
    def __init__(self, db_path: str, clock: Callable[[], float] = time.time) -> None:
        self._clock = clock
        self._lock = threading.Lock()
        if db_path != ":memory:":
            Path(db_path).parent.mkdir(parents=True, exist_ok=True)
        self._conn = sqlite3.connect(db_path, check_same_thread=False)
        with self._lock:
            self._conn.execute("PRAGMA journal_mode=WAL")
            self._conn.executescript(_SCHEMA)
            self._conn.commit()

    def _now(self) -> int:
        return int(self._clock())

    def journal_mode(self) -> str:
        with self._lock:
            row = self._conn.execute("PRAGMA journal_mode").fetchone()
        return str(row[0])

    def ready(self) -> bool:
        try:
            with self._lock:
                self._conn.execute("SELECT 1 FROM prompt_cache LIMIT 1")
        except sqlite3.Error:
            return False
        return True

    def _get(self, cache_key: str) -> CachedPrompt | None:
        with self._lock:
            row = self._conn.execute(
                "SELECT prompt_text, model, expires_at FROM prompt_cache WHERE cache_key = ?",
                (cache_key,),
            ).fetchone()
            if row is None:
                return None
            if row[2] <= self._now():
                self._conn.execute("DELETE FROM prompt_cache WHERE cache_key = ?", (cache_key,))
                self._conn.commit()
                return None
        return CachedPrompt(prompt_text=row[0], model=row[1])

    def _set(
        self,
        cache_key: str,
        skill_slug: str,
        spec_version: str,
        prompt_text: str,
        model: str,
        ttl_seconds: int,
    ) -> None:
        now = self._now()
        with self._lock:
            self._conn.execute(
                "INSERT OR REPLACE INTO prompt_cache VALUES (?, ?, ?, ?, ?, ?, ?)",
                (cache_key, skill_slug, spec_version, prompt_text, model, now, now + ttl_seconds),
            )
            self._conn.commit()

    def _purge_expired(self) -> int:
        """만료 캐시와 보존기간 지난 로그를 삭제. 반환값은 삭제한 캐시 행 수."""
        now = self._now()
        with self._lock:
            cur = self._conn.execute("DELETE FROM prompt_cache WHERE expires_at <= ?", (now,))
            self._conn.execute(
                "DELETE FROM prompt_logs WHERE created_at <= ?", (now - LOG_RETENTION_SECONDS,)
            )
            self._conn.commit()
            return cur.rowcount

    def _log(
        self,
        skill_slug: str,
        spec_version: str,
        status: str,
        model: str | None,
        latency_ms: int,
        ip_hash: str,
        normalized: dict[str, str],
    ) -> None:
        if status not in LOG_STATUSES:
            raise ValueError(f"unknown log status: {status}")
        with self._lock:
            self._conn.execute(
                "INSERT INTO prompt_logs (skill_slug, spec_version, status, model, latency_ms,"
                " ip_hash, input_preview, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                (
                    skill_slug,
                    spec_version,
                    status,
                    model,
                    latency_ms,
                    ip_hash,
                    make_input_preview(normalized),
                    self._now(),
                ),
            )
            self._conn.commit()

    async def get(self, cache_key: str) -> CachedPrompt | None:
        return await asyncio.to_thread(self._get, cache_key)

    async def set(
        self,
        cache_key: str,
        skill_slug: str,
        spec_version: str,
        prompt_text: str,
        model: str,
        ttl_seconds: int = CACHE_TTL_SECONDS,
    ) -> None:
        await asyncio.to_thread(
            self._set, cache_key, skill_slug, spec_version, prompt_text, model, ttl_seconds
        )

    async def purge_expired(self) -> int:
        return await asyncio.to_thread(self._purge_expired)

    async def log(
        self,
        skill_slug: str,
        spec_version: str,
        status: str,
        model: str | None,
        latency_ms: int,
        ip_hash: str,
        normalized: dict[str, str],
    ) -> None:
        await asyncio.to_thread(
            self._log, skill_slug, spec_version, status, model, latency_ms, ip_hash, normalized
        )

    def query_logs(self) -> list[tuple[str, str, str]]:
        """(status, ip_hash, input_preview) 목록. 테스트·운영 점검용."""
        with self._lock:
            rows = self._conn.execute(
                "SELECT status, ip_hash, input_preview FROM prompt_logs ORDER BY id"
            ).fetchall()
        return [(r[0], r[1], r[2]) for r in rows]

    def close(self) -> None:
        with self._lock:
            self._conn.close()
