from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import Settings, get_settings
from app.routes import skills
from app.specs.loader import SpecRegistry


def create_app(settings: Settings | None = None, registry: SpecRegistry | None = None) -> FastAPI:
    settings = settings or get_settings()
    app = FastAPI(title="alkok-ai")
    app.state.settings = settings
    app.state.registry = registry if registry is not None else SpecRegistry.load()

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_methods=["GET", "POST", "OPTIONS"],
        allow_headers=["Content-Type"],
        max_age=86400,
    )
    app.include_router(skills.router)
    return app
