"""
Dental Insurance Verification Platform - Main Entry Point

This module initializes the application and launches the GUI.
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
    """Main entry point for the application."""
    # Initialize settings and logging
    settings = setup_application()

    from src.core.logging import get_logger
    logger = get_logger(__name__)
    logger.info(
        "Starting application",
        app_name=settings.app_name,
        version=settings.app_version,
        debug=settings.debug,
    )

    # Import Qt after logging is configured
    from PySide6.QtWidgets import QApplication
    from PySide6.QtCore import Qt

    # Create Qt application
    app = QApplication(sys.argv)
    app.setApplicationName(settings.app_name)
    app.setApplicationVersion(settings.app_version)
    app.setOrganizationName("Dental Assistant")

    # Enable High DPI scaling
    app.setAttribute(Qt.ApplicationAttribute.AA_UseHighDpiPixmaps)

    # Import and create main window
    from src.ui.main_window import MainWindow

    window = MainWindow()
    window.show()

    logger.info("Application started successfully")

    # Run the application
    exit_code = app.exec()

    logger.info("Application shutting down", exit_code=exit_code)
    sys.exit(exit_code)


if __name__ == "__main__":
    main()
