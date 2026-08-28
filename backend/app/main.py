"""FastAPI application entrypoint for the Fashion Intelligence Engine."""

from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import text

from app import __version__
from app.api.routes import api_router
from app.config import settings
from app.database import SessionLocal, init_db
from app.utils.logging import configure_logging, get_logger

log = get_logger("main")


@asynccontextmanager
async def lifespan(app: FastAPI):
    configure_logging()
    init_db()
    log.info(
        "Fashion Intelligence Engine started (env=%s, ai=%s, live_collectors=%s)",
        settings.environment,
        settings.ai_enabled,
        settings.enable_live_collectors,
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
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix="/api")


@app.get("/health")
def health():
    return {"status": "ok", "version": __version__}


@app.get("/ready")
def ready():
    try:
        with SessionLocal() as db:
            db.execute(text("select 1"))
        return {"status": "ready", "version": __version__}
    except Exception as exc:  # noqa: BLE001
        log.exception("readiness check failed")
        return JSONResponse(
            status_code=503,
            content={"status": "not_ready", "detail": type(exc).__name__},
        )


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    log.exception("unhandled api error", extra={"path": request.url.path})
    return JSONResponse(
        status_code=500,
        content={
            "detail": "Unexpected server error. Check backend logs for request details."
        },
    )
