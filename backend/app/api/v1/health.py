"""Healthcheck and platform configuration status endpoints."""

from fastapi import APIRouter

from app.core.config import get_settings
from app.core.database import engine
from app.schemas.dashboard import HealthOut

router = APIRouter(prefix="/health", tags=["Health"])


@router.get("", response_model=HealthOut, summary="Check backend and database status")
def get_health() -> HealthOut:
    """Return service health, active database dialect, and AI configuration state."""
    settings = get_settings()
    return HealthOut(
        status="ok",
        app_name=settings.app_name,
        environment=settings.app_env,
        database_dialect=engine.dialect.name,
        ai_configured=settings.ai_configured,
    )
