import asyncio
import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

import httpx
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.cache.sqlite_store import SqliteStore
from app.config import Settings, get_settings
from app.nim.client import NimClient
from app.rate_limit.limiter import RateLimiter
from app.routes import skills
from app.specs.auto import SpecResolver
from app.specs.loader import SpecRegistry

logger = logging.getLogger(__name__)


async def _purge_loop(store: SqliteStore, interval: float) -> None:
    while True:
        try:
            await store.purge_expired()
        except Exception:
            # 정리 실패가 요청 처리로 번지지 않도록 기록만 하고 다음 주기에 재시도
            logger.exception("expired cache purge failed")
        await asyncio.sleep(interval)


@asynccontextmanager
async def _lifespan(app: FastAPI) -> AsyncIterator[None]:
    task = asyncio.create_task(
        _purge_loop(app.state.store, app.state.settings.cache_purge_interval_seconds)
    )
    try:
        yield
    finally:
        task.cancel()
        try:
            await task
        except asyncio.CancelledError:
            pass
        # 한 단계가 실패해도 나머지 자원은 닫는다.
        for aclose in (app.state.nim.aclose, app.state.resolver.aclose):
            try:
                await aclose()
            except Exception:
                logger.exception("shutdown cleanup failed: %s", aclose.__qualname__)
        try:
            app.state.store.close()
        except Exception:
            logger.exception("shutdown cleanup failed: store")


def _alkok_be_http() -> httpx.AsyncClient:
    return httpx.AsyncClient(timeout=httpx.Timeout(3.0, connect=2.0))


def create_app(
    settings: Settings | None = None,
    registry: SpecRegistry | None = None,
    store: SqliteStore | None = None,
    nim: NimClient | None = None,
) -> FastAPI:
    settings = settings or get_settings()
    app = FastAPI(title="alkok-ai", lifespan=_lifespan)
    app.state.settings = settings
    app.state.registry = registry if registry is not None else SpecRegistry.load()
    app.state.resolver = SpecResolver(
        app.state.registry,
        _alkok_be_http(),
        settings.alkok_be_base_url,
        settings.auto_spec_ttl_seconds,
    )
    app.state.store = store if store is not None else SqliteStore(settings.sqlite_db_path)
    app.state.limiter = RateLimiter()
    app.state.nim = (
        nim
        if nim is not None
        else NimClient(
            httpx.AsyncClient(timeout=httpx.Timeout(30.0, connect=5.0)),
            settings.nim_base_url,
            settings.nvidia_api_key,
        )
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_methods=["GET", "POST", "OPTIONS"],
        allow_headers=["Content-Type"],
        max_age=86400,
    )
    app.include_router(skills.router)
    return app
