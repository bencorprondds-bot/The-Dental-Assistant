"""
The Dental Assistant — FastAPI Application

Main application factory with HIPAA-compliant middleware stack.
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.config.settings import get_settings
from src.api.middleware.hipaa_audit import HIPAAAuditMiddleware
from src.api.routes import auth, health, patients, verifications, phone, appointments


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application startup and shutdown events."""
    from src.core.logging import get_logger

    logger = get_logger(__name__)
    logger.info("Starting The Dental Assistant API")

    # Initialize database connection pool
    from src.database.connection import get_engine, init_db

    engine = get_engine()
    await init_db(engine)
    logger.info("Database initialized")

    yield

    # Cleanup
    await engine.dispose()
    logger.info("Application shutdown complete")


def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""
    settings = get_settings()

    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        description=(
            "HIPAA-compliant AI-powered dental practice management platform. "
            "Handles phone calls, scheduling, patient onboarding, insurance verification, "
            "records centralization, patient education, and outcome optimization."
        ),
        docs_url="/docs" if settings.debug else None,
        redoc_url="/redoc" if settings.debug else None,
        lifespan=lifespan,
    )

    # CORS
    origins = [o.strip() for o in settings.cors_origins.split(",")]
    app.add_middleware(
        CORSMiddleware,
        allow_origins=origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # HIPAA audit middleware — logs all requests touching PHI
    app.add_middleware(HIPAAAuditMiddleware)

    # Register route modules
    app.include_router(health.router, tags=["Health"])
    app.include_router(auth.router, prefix="/api/v1/auth", tags=["Authentication"])
    app.include_router(patients.router, prefix="/api/v1/patients", tags=["Patients"])
    app.include_router(
        verifications.router, prefix="/api/v1/verifications", tags=["Insurance Verification"]
    )
    app.include_router(
        appointments.router, prefix="/api/v1/appointments", tags=["Scheduling"]
    )
    app.include_router(phone.router, prefix="/api/v1/phone", tags=["Phone System"])

    return app
