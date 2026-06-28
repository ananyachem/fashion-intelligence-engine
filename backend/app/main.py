"""FastAPI application entrypoint for the Fashion Intelligence Engine."""
from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app import __version__
from app.api.routes import api_router
from app.config import settings
from app.database import init_db
from app.utils.logging import configure_logging, get_logger

log = get_logger("main")


@asynccontextmanager
async def lifespan(app: FastAPI):
    configure_logging()
    init_db()
    log.info(
        "Fashion Intelligence Engine started (env=%s, ai=%s, live_collectors=%s)",
        settings.environment, settings.ai_enabled, settings.enable_live_collectors,
    )
    yield


app = FastAPI(
    title="Fashion Intelligence Engine",
    version=__version__,
    description="Predicts emerging fashion trends and high-probability product opportunities.",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix="/api")


@app.get("/health")
def health():
    return {"status": "ok", "version": __version__}
