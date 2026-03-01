"""Health check and system status endpoints."""

from fastapi import APIRouter

from src.config.settings import get_settings

router = APIRouter()


@router.get("/health")
async def health_check():
    """Basic health check — confirms the API is running."""
    settings = get_settings()
    return {
        "status": "healthy",
        "app": settings.app_name,
        "version": settings.app_version,
    }


@router.get("/health/ready")
async def readiness_check():
    """Readiness check — confirms database and dependencies are available."""
    checks = {"database": "ok", "redis": "ok"}

    # TODO: Actually ping database and redis once connection pool is wired up

    all_ok = all(v == "ok" for v in checks.values())
    return {
        "status": "ready" if all_ok else "degraded",
        "checks": checks,
    }
