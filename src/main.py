"""
The Dental Assistant — Main Entry Point

Launches the FastAPI web application server.
"""

import sys
from pathlib import Path

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))


def setup_application():
    """Initialize application components."""
    from src.config.settings import get_settings
    from src.core.logging import setup_logging

    settings = get_settings()

    # Setup logging
    log_dir = Path("logs") if settings.debug else None
    setup_logging(
        log_level=settings.log_level,
        log_dir=log_dir,
        json_logs=not settings.debug,
    )

    return settings


def main():
    """Main entry point — starts the FastAPI server."""
    import uvicorn

    settings = setup_application()

    from src.core.logging import get_logger
    logger = get_logger(__name__)
    logger.info(
        "Starting The Dental Assistant API",
        app_name=settings.app_name,
        version=settings.app_version,
        debug=settings.debug,
    )

    uvicorn.run(
        "src.api.app:create_app",
        factory=True,
        host=settings.api_host,
        port=settings.api_port,
        workers=settings.api_workers if not settings.debug else 1,
        reload=settings.debug,
        log_level=settings.log_level.lower(),
    )


if __name__ == "__main__":
    main()
