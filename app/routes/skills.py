from typing import Any

from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse

from app.specs.loader import SpecRegistry

router = APIRouter()


def _registry(request: Request) -> SpecRegistry:
    registry: SpecRegistry = request.app.state.registry
    return registry


@router.get("/health")
async def health(request: Request) -> dict[str, Any]:
    return {
        "status": "ok",
        "specsLoaded": len(_registry(request)),
        "cacheReady": request.app.state.store.ready(),
    }


@router.get("/v1/skills/{slug}/spec", response_model=None)
async def get_spec(slug: str, request: Request) -> dict[str, Any] | JSONResponse:
    spec = _registry(request).get(slug)
    if spec is None:
        return JSONResponse(
            status_code=404,
            content={"code": "SPEC_NOT_FOUND", "message": "등록되지 않은 스킬입니다."},
        )
    return spec.public_dict()
