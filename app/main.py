"""FastAPI demo app entry point.

This is a minimal but realistic surface that exercises the constraints
seeded in scripts/seed_starter_facts.py. It intentionally avoids any
security-sensitive shortcuts (bare except, string comparison of hashes,
console.log-equivalents) so the constraints have something concrete to
guard against when Cline makes edits.
"""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.db import init_db
from app.routes import health, users

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(_app: FastAPI):
    await init_db()
    logger.info("startup: db initialized")
    yield
    logger.info("shutdown")


app = FastAPI(lifespan=lifespan, title="world-model-mcp starter")

app.include_router(health.router)
app.include_router(users.router)
