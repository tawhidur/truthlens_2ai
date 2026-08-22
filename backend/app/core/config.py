from pydantic_settings import BaseSettings
from pydantic import field_validator
import json
import os


class Settings(BaseSettings):
    app_name: str = "TruthLens AI"
    api_prefix: str = "/api/v1"
    debug: bool = True
    public_api_url: str = "http://localhost:8000/api/v1"

    database_url: str = "sqlite:///./data/truthlens.db"
    redis_url: str = "redis://redis:6379/0"
    celery_broker_url: str = "amqp://guest:guest@rabbitmq:5672//"

    cors_origins: list[str] = [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ]

    max_upload_size_mb: int = 100
    upload_dir: str = "./data/uploads"
    free_scans_per_month: int = 10

    # When False (e.g. on resource-limited shared hosting), skip loading the
    # PyTorch ML models entirely and run on forensic heuristics only.
    enable_ml: bool = True

    # ── Admin auth ──────────────────────────────────────────────────────────
    admin_email: str = "tawhidur@tallykhata.com"
    # Default dev password — OVERRIDE via ADMIN_PASSWORD env var in production.
    admin_password: str = "ChangeMe!2026"
    jwt_secret: str = "truthlens-dev-secret-change-in-production"
    jwt_algorithm: str = "HS256"
    jwt_expire_minutes: int = 720  # 12 hours

    @field_validator("cors_origins", mode="before")
    @classmethod
    def parse_cors(cls, v):
        if isinstance(v, str):
            try:
                return json.loads(v)
            except json.JSONDecodeError:
                return [origin.strip() for origin in v.split(",") if origin.strip()]
        return v

    class Config:
        env_file = ".env"


settings = Settings()

# Resolve relative paths from backend directory
_backend_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if settings.database_url.startswith("sqlite:///./"):
    rel = settings.database_url.replace("sqlite:///./", "")
    settings.database_url = f"sqlite:///{os.path.join(_backend_root, rel)}"
if settings.upload_dir.startswith("./"):
    settings.upload_dir = os.path.join(_backend_root, settings.upload_dir[2:])
