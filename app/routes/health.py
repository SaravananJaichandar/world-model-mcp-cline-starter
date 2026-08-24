"""GET /health endpoint. Trivial; here to show the world-model layer
does not interfere with unrelated routes."""

from fastapi import APIRouter

router = APIRouter(tags=["health"])


@router.get("/health")
async def health() -> dict:
    return {"status": "ok"}
