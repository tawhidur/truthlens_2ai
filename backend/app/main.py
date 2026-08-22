import threading
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes.analysis import router as analysis_router
from app.api.routes.auth import router as auth_router
from app.core.config import settings
from app.db.database import init_db


def _warmup_ml_model() -> None:
    """Preload the AI-detection models in the background so the first
    analysis request isn't delayed by model loading."""
    for module in (
        "app.services.forensics.ml_detector",
        "app.services.forensics.ml_audio_detector",
        "app.services.forensics.ml_video_detector",
    ):
        try:
            mod = __import__(module, fromlist=["is_available"])
            mod.is_available()
        except Exception:
            pass


def _check_production_secrets() -> None:
    """Warn loudly if running with default/dev secrets while debug is off."""
    import logging

    log = logging.getLogger("truthlens.security")
    if settings.debug:
        return
    weak = []
    if settings.jwt_secret == "truthlens-dev-secret-change-in-production":
        weak.append("JWT_SECRET")
    if settings.admin_password == "ChangeMe!2026":
        weak.append("ADMIN_PASSWORD")
    if weak:
        log.warning(
            "SECURITY: running with default %s in non-debug mode. "
            "Set strong values via environment variables before exposing publicly.",
            " and ".join(weak),
        )


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    _check_production_secrets()
    threading.Thread(target=_warmup_ml_model, daemon=True).start()
    yield


app = FastAPI(
    title=settings.app_name,
    description="Multimedia authenticity verification API",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router, prefix=settings.api_prefix)
app.include_router(analysis_router, prefix=settings.api_prefix)


@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": settings.app_name}
