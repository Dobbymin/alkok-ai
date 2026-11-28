import httpx
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.cache.sqlite_store import SqliteStore
from app.config import Settings, get_settings
from app.nim.client import NimClient
from app.rate_limit.limiter import RateLimiter
from app.routes import skills
from app.specs.loader import SpecRegistry


def create_app(
    settings: Settings | None = None,
    registry: SpecRegistry | None = None,
    store: SqliteStore | None = None,
    nim: NimClient | None = None,
) -> FastAPI:
    settings = settings or get_settings()
    app = FastAPI(title="alkok-ai")
    app.state.settings = settings
    app.state.registry = registry if registry is not None else SpecRegistry.load()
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
